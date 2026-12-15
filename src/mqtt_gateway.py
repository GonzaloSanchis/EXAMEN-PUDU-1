"""Pasarela MQTT (paho-mqtt v2) para el broker del PUDU T300."""

from __future__ import annotations

import json
import logging
from typing import Any, Callable

import paho.mqtt.client as mqtt

from src.config import AppConfig

logger = logging.getLogger(__name__)


class MqttGateway:
    """Gestiona la conexión al broker MQTT, suscripciones VDA5050 y publicación."""

    def __init__(
        self,
        config: AppConfig,
        on_telemetry: Callable[[str, dict[str, Any] | str], None],
    ) -> None:
        self.config = config
        self._on_telemetry = on_telemetry
        self.connected = False

        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=config.mqtt_client_id,
        )
        if config.mqtt_username:
            self._client.username_pw_set(config.mqtt_username, config.mqtt_password)

        self._client.on_connect = self._on_connect
        self._client.on_disconnect = self._on_disconnect
        self._client.on_message = self._on_message
        self._client.reconnect_delay_set(min_delay=1, max_delay=10)

    def _on_connect(
        self,
        client: mqtt.Client,
        userdata: object,
        flags: mqtt.ConnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        if reason_code.is_failure:
            self.connected = False
            logger.error("Error de conexión MQTT: %s", reason_code)
            return

        self.connected = True
        sub_topic = self.config.topic("#")
        client.subscribe(sub_topic, qos=0)
        logger.info("Conectado a MQTT %s:%s | Suscrito a %s", self.config.mqtt_host, self.config.mqtt_port, sub_topic)

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: object,
        flags: mqtt.DisconnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        self.connected = False
        if reason_code.is_failure:
            logger.warning("Desconexión MQTT inesperada: %s", reason_code)

    def _on_message(
        self,
        client: mqtt.Client,
        userdata: object,
        msg: mqtt.MQTTMessage,
    ) -> None:
        raw = msg.payload.decode("utf-8", errors="replace")
        try:
            payload: dict[str, Any] | str = json.loads(raw)
        except json.JSONDecodeError:
            payload = raw
        self._on_telemetry(msg.topic, payload)

    def start(self) -> None:
        """Inicia la conexión asíncrona en segundo plano."""
        self._client.connect_async(self.config.mqtt_host, self.config.mqtt_port, keepalive=60)
        self._client.loop_start()

    def stop(self) -> None:
        """Detiene el cliente MQTT limpiamente."""
        self._client.disconnect()
        self._client.loop_stop()
        self.connected = False

    def publish_json(self, topic: str, payload: dict[str, Any], qos: int = 1) -> None:
        """Publica un diccionario JSON en el topic especificado."""
        encoded = json.dumps(payload, ensure_ascii=False)
        info = self._client.publish(topic, payload=encoded, qos=qos)
        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"Error publicando en {topic}: rc={info.rc}")
