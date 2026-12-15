"""Pruebas unitarias para constructores VDA5050 y API FastAPI."""

from fastapi.testclient import TestClient

from src.config import AppConfig
from src.server import create_app
from src.vda5050 import build_action, build_instant_actions, build_order


def test_build_order_minimal() -> None:
    order = build_order("T300", "001", "est_01_cog", order_id="ord-1")
    assert order["manufacturer"] == "T300"
    assert order["serialNumber"] == "001"
    assert order["orderId"] == "ord-1"
    assert order["nodes"][0]["nodeId"] == "est_01_cog"
    assert order["nodes"][0]["released"] is True


def test_build_instant_actions_pick_drop() -> None:
    pick = build_action("pick")
    msg = build_instant_actions("T300", "001", [pick])
    assert msg["actions"][0]["actionType"] == "pick"
    assert msg["actions"][0]["blockingType"] == "HARD"


def test_api_mock_order_and_action() -> None:
    cfg = AppConfig(mock_mode=True)
    app = create_app(cfg)
    with TestClient(app) as client:
        res_cfg = client.get("/api/config")
        assert res_cfg.status_code == 200
        assert res_cfg.json()["mock_mode"] is True

        res_order = client.post("/api/order", json={"node_id": "des_01"})
        assert res_order.status_code == 200
        assert res_order.json()["payload"]["nodes"][0]["nodeId"] == "des_01"

        res_act = client.post("/api/action", json={"action_type": "pick"})
        assert res_act.status_code == 200
        assert res_act.json()["payload"]["actions"][0]["actionType"] == "pick"
