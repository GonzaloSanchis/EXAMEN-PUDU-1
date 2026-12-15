# Bitácora del Proyecto — PUDU T300 VDA5050 Web Control

## 2026-12-15 — Inicio, prueba de broker y Fases 1–2 (Spec-Driven)
- **Contexto:** Se requiere construir una interfaz web interactiva conectada a un backend Python para monitorizar y controlar un robot PUDU T300 (plataforma elevadora WTIDL1) vía VDA5050 sobre MQTT en `10.10.70.180:1883`.
- **Hallazgos en vivo del broker (`10.10.70.180:1883`):**
  - Conexión TCP y handshake MQTT aceptados sin autenticación (`CONNACK rc=0`).
  - Se instaló `paho-mqtt 2.2.0` y se creó un cliente CLI inicial en `03_mqtt_pudu/mqtt_client.py`.
  - Telemetría real observada:
    - `VDA/V2.0.0/T300/SIM001/robot/connection` (`OFFLINE`).
    - `VDA/V2.0.0/T300/001/robot/connection` (`ONLINE`).
    - `VDA/V2.0.0/T300/001/robot/visualization` (mapa `"0#0#MapaEquipo03"`, coordenadas `(x, y, theta)` en vivo).
    - `VDA/V2.0.0/T300/001/robot/state` (batería `85%`, `operatingMode: "MANUAL"`, `lastNodeId: "est_02_dej"`, `actionType: "drop"`, errores `90012` y `90026`).
  - Nota: Los PDFs de referencia no están presentes en el workspace; las especificaciones se han documentado combinando el estándar VDA5050 con la telemetría real observada.
- **Decisiones técnicas:**
  - Backend en Python con **FastAPI + Uvicorn + WebSockets** y `paho-mqtt` como puente hacia el navegador.
  - Inclusión de modo `--mock` para pruebas sin hardware.
- **Estado:** Fases 1 y 2 completadas (`specs/`, `docs/problem-statement/`, `PLAN.md`, `CHECKLIST.md`, `BITACORA.md`).
- **Siguiente paso:** Confirmar parámetros puntuales de `config.ini` del T300 (si aplica) y pasar a la **Fase 3** (implementación en `src/` y `web/`).

## 2026-12-15 — Fase 3: Backend Python + Interfaz Web VDA5050
- **Implementado:**
  - `src/config.py`, `src/vda5050.py`, `src/mqtt_gateway.py`, `src/mock_robot.py`, `src/server.py`.
  - Interfaz web en `web/index.html`, `web/styles.css`, `web/app.js` con telemetría en vivo, mapa 2D, flechas `pick`/`drop`, órdenes a nodos preconfigurados/personalizados, acciones instantáneas, Modo Seguro y consola MQTT.
  - Tests unitarios en `tests/test_vda5050.py` (`3 passed`).
- **Arranque:** Servidor FastAPI lanzado en `http://127.0.0.1:8000` conectado a `10.10.70.180:1883`.
