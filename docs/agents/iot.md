# IoT (balanzas, sensores) para agentes

Plan completo y hardware: `docs/plan/07-iot.md`.

## Contrato
- MQTT 3.1.1/5 sobre Mosquitto. Topic `cba/<local>/<dispositivo>/<metrica>`; métricas: `peso_g`, `temp_c`, `energia_wh`, `puerta`.
- Payload: `{"device_id","seq","ts","valor","unidad","insumo"?,"bateria"?}`. QoS 1. Idempotencia por UNIQUE(device_id, seq).
- Último mensaje retenido `cba/<local>/<dispositivo>/estado` = `online|offline` (Last Will).

## Reglas
1. Una lectura **nunca** escribe en el kardex. Se convierte en `conteo_fisico` (peso neto = bruto − tara del contenedor) y el admin concilia (`ajustar_por_conteo`) o se concilia automático solo si la diferencia está dentro de la tolerancia configurada.
2. Filtrar ruido: mediana de 5 lecturas estables (variación < 2 g durante 3 s) antes de registrar un conteo.
3. Temperatura de refrigerador fuera de rango (> 5 °C por > 30 min) genera alerta de inocuidad, no movimiento de inventario.
4. Si los dispositivos no llegan o fallan: `iot-simular` publica lecturas creíbles con el mismo contrato (etiquetadas `origen='iot-simulado'`). La demo no depende del hardware.

## Seguridad en el servidor de demo
`allow_anonymous false`, usuario y clave por dispositivo, ACL que solo permite publicar en su propio topic, TLS si sale de la red local.
