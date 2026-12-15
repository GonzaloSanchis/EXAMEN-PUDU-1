"""Simulador VDA5050 en memoria para pruebas sin robot físico (--mock)."""

from __future__ import annotations

import asyncio
import math
from typing import Any, Callable

from src.config import AppConfig
from src.vda5050 import next_header_id, utc_timestamp

MOCK_NODE_COORDS: dict[str, tuple[float, float]] = {
    "ini_01": (0.0, 0.0),
    "est_01_cog": (2.2, 1.5),
    "est_01_dej": (2.2, 2.5),
    "est_02_cog": (4.2, 0.8),
    "est_02_dej": (4.2, 1.2),
    "des_01": (6.0, 1.0),
}


class MockRobot:
    """Simula telemetría connection, visualization y state del PUDU T300."""

    def __init__(
        self,
        config: AppConfig,
        on_telemetry: Callable[[str, dict[str, Any]], None],
    ) -> None:
        self.config = config
        self._on_telemetry = on_telemetry
        self._task: asyncio.Task[None] | None = None
        self._x = 4.17
        self._y = 1.17
        self._theta = -3.12
        self._battery = 85
        self._operating_mode = "AUTOMATIC"
        self._paused = False
        self._driving = False
        self._order_id = ""
        self._order_update_id = 0
        self._last_node = "ini_01"
        self._action_states: list[dict[str, Any]] = []

    def start(self) -> None:
        """Arranca el bucle periódico de telemetría simulada."""
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        """Detiene el simulador."""
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    def handle_order(self, order: dict[str, Any]) -> None:
        """Procesa una orden recibida en modo simulación."""
        self._order_id = order.get("orderId", "")
        self._order_update_id = order.get("orderUpdateId", 0)
        nodes = order.get("nodes") or []
        if nodes:
            target = nodes[-1].get("nodeId", self._last_node)
            self._last_node = target
            if target in MOCK_NODE_COORDS:
                self._x, self._y = MOCK_NODE_COORDS[target]
            self._driving = False

    def handle_instant_actions(self, msg: dict[str, Any]) -> None:
        """Procesa acciones instantáneas en modo simulación."""
        for action in msg.get("actions", []):
            atype = action.get("actionType", "")
            aid = action.get("actionId", "")
            if atype == "startPause":
                self._paused = True
            elif atype == "stopPause":
                self._paused = False
            elif atype == "cancelOrder":
                self._order_id = ""
                self._driving = False
            self._action_states = [
                {
                    "actionId": aid,
                    "actionType": atype,
                    "actionStatus": "FINISHED",
                    "actionDescription": f"Simulado: {atype}",
                    "resultDescription": "OK",
                }
            ]

    async def _run_loop(self) -> None:
        tick = 0
        while True:
            tick += 1
            self._theta = ((self._theta + 0.02 + math.pi) % (2 * math.pi)) - math.pi
            ts = utc_timestamp()

            self._on_telemetry(
                self.config.topic("connection"),
                {
                    "headerId": next_header_id(),
                    "timestamp": ts,
                    "version": "2.0.0",
                    "manufacturer": self.config.manufacturer,
                    "serialNumber": self.config.serial_number,
                    "connectionState": "ONLINE",
                },
            )
            self._on_telemetry(
                self.config.topic("visualization"),
                {
                    "headerId": next_header_id(),
                    "timestamp": ts,
                    "version": "1.0.23.189128f@mock",
                    "manufacturer": self.config.manufacturer,
                    "serialNumber": self.config.serial_number,
                    "agvPosition": {
                        "x": round(self._x, 4),
                        "y": round(self._y, 4),
                        "theta": round(self._theta, 4),
                        "mapId": self.config.default_map_id,
                        "positionInitialized": True,
                    },
                },
            )
            if tick % 2 == 0:
                self._on_telemetry(
                    self.config.topic("state"),
                    {
                        "headerId": next_header_id(),
                        "timestamp": ts,
                        "version": "1.0.23.189128f@mock",
                        "manufacturer": self.config.manufacturer,
                        "serialNumber": self.config.serial_number,
                        "orderId": self._order_id,
                        "orderUpdateId": self._order_update_id,
                        "lastNodeId": self._last_node,
                        "lastNodeSequenceId": 0,
                        "driving": self._driving,
                        "paused": self._paused,
                        "operatingMode": self._operating_mode,
                        "batteryState": {
                            "batteryCharge": self._battery,
                            "charging": False,
                            "batteryVoltage": 48.2,
                        },
                        "safetyState": {"eStop": "NONE", "fieldViolation": False},
                        "agvPosition": {
                            "x": round(self._x, 4),
                            "y": round(self._y, 4),
                            "theta": round(self._theta, 4),
                            "mapId": self.config.default_map_id,
                            "positionInitialized": True,
                        },
                        "actionStates": self._action_states,
                        "nodeStates": [],
                        "edgeStates": [],
                        "errors": [],
                    },
                )
            await asyncio.sleep(1.0)
