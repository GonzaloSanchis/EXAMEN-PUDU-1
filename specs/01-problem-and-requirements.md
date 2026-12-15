# 01 — Definición del Problema y Requisitos

## 1. Contexto y Objetivo
Se requiere desarrollar una **interfaz web interactiva (HTML/CSS/JS)** respaldada por un **backend en Python** para monitorizar y controlar un robot móvil autónomo **PUDU T300** (variante con plataforma elevadora **WTIDL1**) mediante el protocolo **VDA5050 sobre MQTT**, conectando al broker en **`10.10.70.180:1883`**.

Dado que los navegadores web no pueden abrir sockets TCP MQTT nativos sin un puente, el backend en Python actuará como pasarela entre el broker MQTT y el navegador (vía WebSocket/SSE + API REST), además de ofrecer un **modo simulación (`--mock`)** para pruebas seguras sin hardware real.

## 2. Actores
- **Operador / Ingeniero de pruebas:** Monitoriza el estado del robot, envía órdenes de movimiento entre nodos y acciona la plataforma elevadora (`pick`/`drop`) o comandos de seguridad.
- **Backend Python (Gateway VDA5050):** Mantiene la conexión MQTT con `10.10.70.180:1883`, valida/construye mensajes VDA5050 y retransmite telemetría al navegador.
- **Robot PUDU T300:** Publica `connection`, `visualization`, `state` (y `factsheet` si aplica) y consume `order` e `instantActions`.

## 3. Requisitos Funcionales (RF)
### Monitorización en tiempo real (Lectura)
- **RF-01 Batería:** Mostrar porcentaje de carga (`batteryCharge`), estado de carga (`charging`) y voltaje/alcance si están disponibles.
- **RF-02 Estado del robot:** Mostrar estado de conexión (`ONLINE`/`OFFLINE`), modo de operación (`AUTOMATIC`, `MANUAL`, `SEMIAUTOMATIC`), `driving`, `paused` y estado de seguridad (`eStop`, `fieldViolation`).
- **RF-03 Ejecución de órdenes:** Mostrar `orderId`, `orderUpdateId`, `lastNodeId`, `lastNodeSequenceId`, estados de nodos/aristas/acciones (`nodeStates`, `edgeStates`, `actionStates`) y lista de errores/advertencias (`errors`).
- **RF-04 Coordenadas y mapa:** Mostrar `(x, y, theta)` y `mapId` actual, más una vista 2D esquemática con la posición del robot y los puntos conocidos.

### Control desde la interfaz (Escritura)
- **RF-05 Plataforma elevadora:** Dos controles claros (**flecha arriba** para elevar / `pick`, **flecha abajo** para descender / `drop`), vinculados a confirmación de seguridad.
- **RF-06 Órdenes de movimiento:** Envío de órdenes VDA5050 hacia puntos preconfigurados (`ini_01`, `est_01_cog`, `est_01_dej`, `est_02_cog`, `est_02_dej`, `des_01`) y puntos personalizados introducidos dinámicamente.
- **RF-07 Acciones instantáneas:** Soporte para `startPause`, `stopPause`, `cancelOrder` y `switchMap` (según soporte del robot).
- **RF-08 Consola de trazas:** Registro en vivo de mensajes JSON enviados y recibidos por MQTT.

## 4. Requisitos No Funcionales y Seguridad Operativa
- **RNF-01 Seguridad operativa:** Interruptor de **Modo Seguro / Confirmación previa** antes de enviar órdenes de movimiento o elevación/descenso.
- **RNF-02 Modo simulación (`--mock`):** Posibilidad de arrancar el backend sin conexión física al robot, generando telemetría VDA5050 simulada coherente.
- **RNF-03 Reconexión y resiliencia:** Reconexión automática al broker MQTT y manejo claro de errores de red o rechazo de mensajes.
- **RNF-04 Trazabilidad:** Código tipado, modular y documentado siguiendo Spec-Driven Development.
