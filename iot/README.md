# IoT — contrato (detalle en docs/agents/iot.md)

Topic: `cba/<local>/<dispositivo>/<metrica>` · ej. `cba/valle/balanza-carne/peso_g`
Payload JSON: `{"device_id":"balanza-carne","seq":1532,"ts":"2026-11-28T12:16:03-04:00","valor":2440.5,"unidad":"g","insumo":"INS-01","bateria":87}`
QoS 1. Duplicados se descartan por (device_id, seq). Las lecturas NUNCA modifican el kardex: generan conteos físicos para conciliar.
Simulador (F15): `uv run python -m cba.cli iot-simular --insumo INS-01`.
