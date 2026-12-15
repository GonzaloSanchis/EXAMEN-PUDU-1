# 03 — Arquitectura del Sistema e Interfaz Web

## 1. Arquitectura General
```text
[Navegador Web (HTML/JS)]
        ▲  │  WebSocket (/ws) + REST (/api/*)
        │  ▼
[Backend Python (FastAPI + Uvicorn)]
   ├── MqttGateway (paho-mqtt) ◄──► Broker MQTT (10.10.70.180:1883)
   ├── MockSimulator (--mock)       (opcional sin robot físico)
   └── VdaOrderBuilder              (construcción/validación de JSON)
```

## 2. Backend Python (`src/`)
- **`config.py`**: Carga variables de entorno (`.env`) y argumentos CLI (`--mock`, `--host`, `--port`).
- **`mqtt_gateway.py`**: Conexión a `10.10.70.180:1883`, suscripción a `VDA/V2.0.0/T300/<serial>/robot/#`, publicación en `order` e `instantActions`, y cola/broadcast hacia WebSockets.
- **`vda5050.py`**: Generadores de mensajes `order` e `instantActions` (`pick`, `drop`, `startPause`, `stopPause`, `cancelOrder`, `switchMap`) con `headerId` incremental y `timestamp` ISO-8601 UTC.
- **`mock_robot.py`**: Simulador VDA5050 que emite `connection`, `visualization` y `state` periódicos y responde a órdenes/acciones en modo `--mock`.
- **`server.py`**: Aplicación FastAPI que sirve `web/index.html`, expone `/api/status`, `/api/order`, `/api/action`, `/api/config` y `/ws` para telemetría y trazas MQTT en tiempo real.

## 3. Interfaz Web (`web/`)
- **Panel de Estado y Telemetría:** Conexión, modo de operación, batería, `eStop`, `orderId`, `lastNodeId`, `actionStates` y `errors`.
- **Mapa 2D Esquemático (Canvas/SVG):** Dibuja posición `(x, y, theta)` del robot y los nodos conocidos (`ini_01`, `est_01_cog`, `est_01_dej`, `est_02_cog`, `est_02_dej`, `des_01`).
- **Panel de Control:**
  - Botones de plataforma elevadora: **Flecha Arriba (`pick`)** y **Flecha Abajo (`drop`)**.
  - Selector de destino preconfigurado + campo para nodo personalizado.
  - Botones de acción instantánea: `startPause`, `stopPause`, `cancelOrder`.
  - Toggle de **Modo Seguro** (confirmación antes de enviar).
- **Consola MQTT en vivo:** Visor de mensajes JSON enviados/recibidos con filtro por topic.
