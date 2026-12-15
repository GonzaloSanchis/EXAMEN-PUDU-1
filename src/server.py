"""Servidor FastAPI + WebSocket para la interfaz web VDA5050 del PUDU T300."""

from __future__ import annotations

import argparse
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import AppConfig
from src.mock_robot import MockRobot
from src.mqtt_gateway import MqttGateway
from src.vda5050 import build_action, build_instant_actions, build_order

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


class OrderRequest(BaseModel):
    """Petición para enviar una orden de movimiento VDA5050."""

    node_id: str = Field(..., min_length=1, max_length=128)
    order_id: str | None = None
    order_update_id: int = 0


class ActionRequest(BaseModel):
    """Petición para enviar una acción instantánea VDA5050."""

    action_type: str = Field(..., min_length=1, max_length=64)
    blocking_type: str = "HARD"
    parameters: list[dict[str, Any]] = Field(default_factory=list)


class AppState:
    """Estado compartido del servidor: última telemetría y clientes WebSocket."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.loop: asyncio.AbstractEventLoop | None = None
        self.clients: set[WebSocket] = set()
        self.latest: dict[str, Any] = {
            "connection": None,
            "visualization": None,
            "state": None,
            "factsheet": None,
        }
        self.mqtt: MqttGateway | None = None
        self.mock: MockRobot | None = None

    def on_telemetry_threadsafe(self, topic: str, payload: dict[str, Any] | str) -> None:
        """Recibe mensajes desde el hilo de paho-mqtt o mock y los reenvía al loop."""
        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(
                asyncio.create_task,
                self._process_telemetry(topic, payload),
            )

    async def _process_telemetry(self, topic: str, payload: dict[str, Any] | str) -> None:
        suffix = topic.rsplit("/", 1)[-1]
        if suffix in self.latest and isinstance(payload, dict):
            self.latest[suffix] = payload
        await self.broadcast({"type": "mqtt_rx", "topic": topic, "payload": payload})

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Envía un evento JSON a todos los navegadores conectados."""
        dead: list[WebSocket] = []
        for ws in list(self.clients):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.clients.discard(ws)


def create_app(config: AppConfig | None = None) -> FastAPI:
    """Crea la instancia FastAPI configurada."""
    cfg = config or AppConfig()
    state = AppState(cfg)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        state.loop = asyncio.get_running_loop()
        if cfg.mock_mode:
            logger.info("Arrancando en MODO SIMULACIÓN (--mock)")
            state.mock = MockRobot(cfg, lambda t, p: asyncio.create_task(state._process_telemetry(t, p)))
            state.mock.start()
        else:
            state.mqtt = MqttGateway(cfg, state.on_telemetry_threadsafe)
            state.mqtt.start()
        try:
            yield
        finally:
            if state.mock:
                await state.mock.stop()
            if state.mqtt:
                state.mqtt.stop()

    app = FastAPI(title="PUDU T300 VDA5050 Control", lifespan=lifespan)
    app.state.ctx = state

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html")

    @app.get("/api/config")
    async def get_config() -> dict[str, Any]:
        return {
            "mqtt_host": cfg.mqtt_host,
            "mqtt_port": cfg.mqtt_port,
            "base_topic": cfg.base_topic,
            "manufacturer": cfg.manufacturer,
            "serial_number": cfg.serial_number,
            "default_map_id": cfg.default_map_id,
            "mock_mode": cfg.mock_mode,
            "known_nodes": cfg.known_nodes,
            "mqtt_connected": True if cfg.mock_mode else bool(state.mqtt and state.mqtt.connected),
        }

    @app.get("/api/status")
    async def get_status() -> dict[str, Any]:
        return {
            "mqtt_connected": True if cfg.mock_mode else bool(state.mqtt and state.mqtt.connected),
            "mock_mode": cfg.mock_mode,
            "latest": state.latest,
        }

    @app.post("/api/order")
    async def send_order(req: OrderRequest) -> dict[str, Any]:
        payload = build_order(
            manufacturer=cfg.manufacturer,
            serial_number=cfg.serial_number,
            node_id=req.node_id.strip(),
            order_id=req.order_id,
            order_update_id=req.order_update_id,
        )
        topic = cfg.topic("order")
        if cfg.mock_mode and state.mock:
            state.mock.handle_order(payload)
        elif state.mqtt:
            try:
                state.mqtt.publish_json(topic, payload, qos=1)
            except Exception as exc:
                raise HTTPException(status_code=502, detail=str(exc)) from exc
        await state.broadcast({"type": "mqtt_tx", "topic": topic, "payload": payload})
        return {"ok": True, "topic": topic, "payload": payload}

    @app.post("/api/action")
    async def send_action(req: ActionRequest) -> dict[str, Any]:
        action = build_action(
            action_type=req.action_type.strip(),
            blocking_type=req.blocking_type,
            parameters=req.parameters,
        )
        payload = build_instant_actions(
            manufacturer=cfg.manufacturer,
            serial_number=cfg.serial_number,
            actions=[action],
        )
        topic = cfg.topic("instantActions")
        if cfg.mock_mode and state.mock:
            state.mock.handle_instant_actions(payload)
        elif state.mqtt:
            try:
                state.mqtt.publish_json(topic, payload, qos=1)
            except Exception as exc:
                raise HTTPException(status_code=502, detail=str(exc)) from exc
        await state.broadcast({"type": "mqtt_tx", "topic": topic, "payload": payload})
        return {"ok": True, "topic": topic, "payload": payload}

    @app.websocket("/ws")
    async def websocket_endpoint(ws: WebSocket) -> None:
        await ws.accept()
        state.clients.add(ws)
        await ws.send_json({"type": "snapshot", "latest": state.latest})
        try:
            while True:
                await ws.receive_text()
        except WebSocketDisconnect:
            state.clients.discard(ws)

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor web VDA5050 para PUDU T300")
    parser.add_argument("--host", default=None, help="Host HTTP (defecto: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=None, help="Puerto HTTP (defecto: 8000)")
    parser.add_argument("--mock", action="store_true", help="Activar modo simulación sin robot físico")
    args = parser.parse_args()

    cfg = AppConfig()
    if args.host:
        cfg.web_host = args.host
    if args.port:
        cfg.web_port = args.port
    if args.mock:
        cfg.mock_mode = True

    uvicorn.run(create_app(cfg), host=cfg.web_host, port=cfg.web_port)


if __name__ == "__main__":
    main()
