"""Constructores de mensajes VDA5050 para PUDU T300."""

from __future__ import annotations

import itertools
import uuid
from datetime import datetime, timezone
from typing import Any

_header_counter = itertools.count(1)


def utc_timestamp() -> str:
    """Devuelve timestamp ISO-8601 UTC con milisegundos."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def next_header_id() -> int:
    """Devuelve un headerId incremental."""
    return next(_header_counter)


def build_action(
    action_type: str,
    blocking_type: str = "HARD",
    parameters: list[dict[str, Any]] | None = None,
    action_id: str | None = None,
) -> dict[str, Any]:
    """Construye una acción VDA5050."""
    return {
        "actionType": action_type,
        "actionId": action_id or str(uuid.uuid4()),
        "blockingType": blocking_type,
        "actionParameters": parameters or [],
    }


def build_instant_actions(
    manufacturer: str,
    serial_number: str,
    actions: list[dict[str, Any]],
    version: str = "2.0.0",
) -> dict[str, Any]:
    """Construye un mensaje VDA5050 instantActions."""
    return {
        "headerId": next_header_id(),
        "timestamp": utc_timestamp(),
        "version": version,
        "manufacturer": manufacturer,
        "serialNumber": serial_number,
        "actions": actions,
    }


def build_order(
    manufacturer: str,
    serial_number: str,
    node_id: str,
    order_id: str | None = None,
    order_update_id: int = 0,
    node_actions: list[dict[str, Any]] | None = None,
    version: str = "2.0.0",
) -> dict[str, Any]:
    """Construye una orden VDA5050 mínima de desplazamiento hacia node_id."""
    return {
        "headerId": next_header_id(),
        "timestamp": utc_timestamp(),
        "version": version,
        "manufacturer": manufacturer,
        "serialNumber": serial_number,
        "orderId": order_id or f"web-{uuid.uuid4().hex[:8]}",
        "orderUpdateId": order_update_id,
        "nodes": [
            {
                "nodeId": node_id,
                "sequenceId": 0,
                "released": True,
                "actions": node_actions or [],
            }
        ],
        "edges": [],
    }
