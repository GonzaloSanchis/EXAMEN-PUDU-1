# 02 — Especificación Técnica PUDU T300 & VDA5050

> **Nota:** Los PDFs de referencia (`VDA5050-V3.0.0-2025-03.pdf`, `EN_T300 Operation Guide v1.0.2_20240828.pdf`, `VDA5050 Instruction Manual.pdf`) no se encuentran en el workspace actual; esta especificación combina los requisitos del estándar VDA5050 con **telemetría real observada en vivo** en el broker `10.10.70.180:1883`.

## 1. Diferencias clave observadas frente a VDA5050 estándar
| Aspecto | Estándar VDA5050 v2/v3 | Implementación observada en PUDU T300 (`10.10.70.180:1883`) |
|---|---|---|
| **Jerarquía de topics** | `<interface>/<majorVersion>/<manufacturer>/<serialNumber>/<topic>` | `VDA/V2.0.0/T300/001/robot/<topic>` (incluye prefijo `robot/`) |
| **Versión en topic vs payload** | Coincide con versión VDA | Topic usa `V2.0.0`; en `state`/`visualization` aparece `"version": "1.0.23.189128f@dev_v1"` |
| **Mapa (`mapId`)** | String libre | Formato compuesto observado: `"0#0#MapaEquipo03"` (también visto `"0#0#MapaEquipo04"` en error) |
| **Nodos conocidos** | Nodos del grafo | Observados en `state`: `est_02_dej`, `est_02_cog` |

## 2. Topics MQTT esperados
- **Suscripción (Robot → Sistema):**
  - `VDA/V2.0.0/T300/001/robot/connection`
  - `VDA/V2.0.0/T300/001/robot/visualization`
  - `VDA/V2.0.0/T300/001/robot/state`
  - `VDA/V2.0.0/T300/001/robot/factsheet` *(si está habilitado)*
- **Publicación (Sistema → Robot):**
  - `VDA/V2.0.0/T300/001/robot/order`
  - `VDA/V2.0.0/T300/001/robot/instantActions`

## 3. Estructura de mensajes principales
### `order` (resumen VDA5050)
```json
{
  "headerId": 1,
  "timestamp": "2026-12-15T18:30:00.000Z",
  "version": "2.0.0",
  "manufacturer": "T300",
  "serialNumber": "001",
  "orderId": "ord-001",
  "orderUpdateId": 0,
  "nodes": [
    {
      "nodeId": "des_01",
      "sequenceId": 0,
      "released": true,
      "actions": []
    }
  ],
  "edges": []
}
```
### `instantActions` (resumen VDA5050)
```json
{
  "headerId": 2,
  "timestamp": "2026-12-15T18:30:05.000Z",
  "version": "2.0.0",
  "manufacturer": "T300",
  "serialNumber": "001",
  "actions": [
    {
      "actionType": "startPause",
      "actionId": "act-001",
      "blockingType": "HARD",
      "actionParameters": []
    }
  ]
}
```

## 4. Acciones de plataforma y control
- **Elevación / Descenso:** `pick` (elevar plataforma) y `drop` (descender plataforma). En telemetría real se observó `actionType: "drop"` con `actionStatus: "RUNNING"`.
- **Control instantáneo:** `startPause`, `stopPause`, `cancelOrder`, `switchMap` (verificar parámetros exactos en `VDA5050 Instruction Manual.pdf` / `config.ini`).
- **Errores observados en vivo:**
  - `90012`: `order's nodePosition not in map error` (ej. nodo no pertenece al `mapId` activo).
  - `90026`: `Mode not support control error` (intento de acción en modo `MANUAL`).

## 5. Parámetros a confirmar en `config.ini` del PUDU T300
1. Confirmar `serialNumber` (`001` vs `SIM001`) y `manufacturer` (`T300`).
2. Confirmar si el prefijo `robot/` en los topics es fijo para `order` e `instantActions`.
3. Confirmar `mapId` exacto activo (`0#0#MapaEquipo03` u otro).
4. Confirmar si `pick` / `drop` requieren `actionParameters` específicos (altura, `stationType`, etc.) en la variante **WTIDL1**.
