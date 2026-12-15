"""Configuración del gateway VDA5050 y servidor web."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


KNOWN_NODES: list[str] = [
    "ini_01",
    "est_01_cog",
    "est_01_dej",
    "est_02_cog",
    "est_02_dej",
    "des_01",
    "des_02",
    "des_03",
    "des_04",
]


@dataclass(slots=True)
class AppConfig:
    """Parámetros de conexión MQTT, identidad VDA5050 y servidor web."""

    mqtt_host: str = os.getenv("MQTT_HOST", "10.10.70.180")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    mqtt_username: str | None = os.getenv("MQTT_USERNAME") or None
    mqtt_password: str | None = os.getenv("MQTT_PASSWORD") or None
    mqtt_client_id: str = os.getenv("MQTT_CLIENT_ID", "pudu-vda5050-web")

    vda_interface: str = os.getenv("VDA_INTERFACE", "VDA")
    vda_version: str = os.getenv("VDA_VERSION", "V2.0.0")
    manufacturer: str = os.getenv("ROBOT_MANUFACTURER", "T300")
    serial_number: str = os.getenv("ROBOT_SERIAL_NUMBER", "001")
    topic_prefix: str = os.getenv("ROBOT_TOPIC_PREFIX", "robot")
    default_map_id: str = os.getenv("DEFAULT_MAP_ID", "0#0#MapaEquipo03")

    web_host: str = os.getenv("WEB_HOST", "127.0.0.1")
    web_port: int = int(os.getenv("WEB_PORT", "8000"))
    mock_mode: bool = os.getenv("MOCK_MODE", "false").lower() in ("1", "true", "yes")
    known_nodes: list[str] = field(default_factory=lambda: list(KNOWN_NODES))

    @property
    def base_topic(self) -> str:
        """Prefijo base de topics VDA5050 del robot."""
        parts = [self.vda_interface, self.vda_version, self.manufacturer, self.serial_number]
        if self.topic_prefix:
            parts.append(self.topic_prefix)
        return "/".join(parts)

    def topic(self, suffix: str) -> str:
        """Construye un topic completo para el robot."""
        return f"{self.base_topic}/{suffix.lstrip('/')}"
