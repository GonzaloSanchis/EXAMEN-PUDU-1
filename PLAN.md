# Plan de Desarrollo (Spec-Driven)

## Fase 1: Preparación del Repositorio y Especificaciones
- [x] Estructura base del repositorio (`docs/`, `specs/`, `src/`, `web/`, `tests/`, `.gitignore`, `.env.example`).
- [x] Documentación del problema (`specs/01-problem-and-requirements.md`, `docs/problem-statement/README.md`).
- [x] Especificación técnica VDA5050 / PUDU T300 (`specs/02-pudu-vda5050-spec.md`).
- [x] Diseño de arquitectura y UI (`specs/03-architecture-and-ui.md`).

## Fase 2: Plan, Checklist y Bitácora
- [x] `PLAN.md`
- [x] `CHECKLIST.md`
- [x] `BITACORA.md`

## Fase 3: Implementación Backend Python + Interfaz Web
1. **Hito 3.1 — Núcleo VDA5050 y Configuración (`src/config.py`, `src/vda5050.py`):**
   - Modelos y constructores de mensajes `order` e `instantActions`.
2. **Hito 3.2 — Pasarela MQTT y Simulador (`src/mqtt_gateway.py`, `src/mock_robot.py`):**
   - Conexión a `10.10.70.180:1883` con `paho-mqtt` y modo `--mock`.
3. **Hito 3.3 — Servidor Web FastAPI + WebSocket (`src/server.py`):**
   - Endpoints REST y stream WebSocket para telemetría y trazas.
4. **Hito 3.4 — Interfaz Web Interactiva (`web/index.html`, `web/styles.css`, `web/app.js`):**
   - Panel de telemetría, mapa 2D, flechas de elevación/descenso, órdenes y consola MQTT.
5. **Hito 3.5 — Pruebas y Documentación (`tests/`, `README.md`):**
   - Tests unitarios del constructor VDA5050 y pruebas en modo `--mock` y contra el broker real.
