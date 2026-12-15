# Checklist de Verificación

## Fase 1 — Estructura y Especificaciones
- [x] Crear `.gitignore` y `.env.example` con parámetros del broker `10.10.70.180:1883`
- [x] Crear `docs/problem-statement/README.md`
- [x] Crear `specs/01-problem-and-requirements.md`
- [x] Crear `specs/02-pudu-vda5050-spec.md`
- [x] Crear `specs/03-architecture-and-ui.md`
- [x] Crear carpetas `src/`, `web/`, `tests/`

## Fase 2 — Gestión del Proyecto
- [x] Crear `PLAN.md`
- [x] Crear `CHECKLIST.md`
- [x] Crear `BITACORA.md`

## Fase 3 — Implementación y Pruebas
- [x] Implementar `src/config.py` y `src/vda5050.py`
- [x] Implementar `src/mqtt_gateway.py`
- [x] Implementar `src/mock_robot.py` (`--mock`)
- [x] Implementar `src/server.py` (FastAPI + WebSocket)
- [x] Implementar `web/index.html`, `web/styles.css`, `web/app.js`
- [x] Ejecutar tests unitarios en `tests/` (`3 passed`)
- [ ] Validar lectura/escritura en vivo desde navegador con el PUDU T300 (`http://127.0.0.1:8000`)
