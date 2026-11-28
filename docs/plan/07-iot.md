# 07 · IoT: stock al gramo, gastos y frío

> **Estado (28/11): descartado del MVP.** El IoT no aparece en la rúbrica ni en el reglamento. El Arduino Uno no tiene red: haría falta celda de carga, módulo HX711 y un puente serial a la API (2-3 h por 0 puntos). Este documento queda como hoja de ruta.

Reglas para agentes: `docs/agents/iot.md`. Contrato: `iot/README.md`.

## Para qué sirve cada sensor
| Sensor | Mide | Valor para el negocio | Prioridad |
|---|---|---|---|
| **Balanza bajo contenedor** (celda de carga + HX711 + ESP32) | Peso de carne, naranja, aceite | Existencia real → consumo real → anomalías (opción 3 del reto) | Alta |
| Temperatura de refrigerador (DS18B20/SHT31) | °C | Merma por cadena de frío, evidencia sanitaria | Media |
| Medidor de energía / enchufe inteligente | Wh de freidora, refrigerador | Gasto indirecto por día → costo real por plato (futuro) | Baja |
| Sensor de puerta | Aperturas del refrigerador | Correlación con pérdidas de frío | Baja |

## Flujo
`ESP32 → MQTT (Mosquitto) → ingesta (dedupe por device_id+seq) → lectura_iot → estabilización (mediana de 5, variación < 2 g en 3 s) → conteo_fisico (peso − tara) → conciliación con kardex → anomalía o ajuste aprobado`.

Principio contable: el sensor **observa**, el kardex **registra**. Una lectura nunca cambia el inventario por sí sola: genera un conteo que el administrador concilia (o se autoconcilia dentro de una tolerancia). Así una celda que deriva no "roba" carne del sistema.

## Limitaciones conocidas de las celdas de carga baratas
- Deriva y fluencia (creep) con temperatura y carga sostenida; la HX711 rara vez es la culpable, suele ser la celda o el montaje ([SparkFun](https://community.sparkfun.com/t/hx711-drift-problem/38266), [24 h de datos HX711](https://newscrewdriver.com/2023/07/13/observations-on-24-hours-of-hx711-data), [Hackaday](https://hackaday.io/project/139272/log/150795-strain-gauge-stability-under-load)).
- Mitigación: tara antes de cada pesaje, montaje rígido, celdas con compensación de temperatura, registrar temperatura junto al peso, recalibrar con peso patrón semanal.
- Dentro de un refrigerador la deriva por temperatura es menor si la temperatura es estable; validar en sitio.

## Si los dispositivos llegan el sábado
1. Pedir a los organizadores: protocolo (MQTT, HTTP, BLE, serie), formato, frecuencia, si traen firmware o hay que flashear.
2. Adaptador de entrada al contrato de `iot/README.md`; todo lo demás no cambia.
3. Si nada funciona en 30 minutos: simulador y seguir. La demo no depende del hardware.

## Hardware de referencia para un piloto (precios a cotizar en Cochabamba)
ESP32 DevKit · módulo HX711 · celda de carga 5-20 kg o plataforma de 4 celdas 50 kg · fuente 5 V estable · caja. Una balanza comercial con salida RS-232/USB es la alternativa robusta (ya calibrada y con aprobación de modelo IBMETRO; ver `05-legal-tributario-administrativo.md`).
