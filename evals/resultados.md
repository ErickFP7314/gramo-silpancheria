# Resultados de la evaluación: IA frente al método tradicional

> **Los datos son SINTÉTICOS** (`origen='sintetico'`, semilla 20261128). Estos resultados miden los métodos sobre una historia simulada con supuestos nuestros; no demuestran mejora en un restaurante real. Con datos reales que entreguen los organizadores se repite `make eval`.

- Fecha de la corrida: 2026-11-28
- Semilla: 20261128
- Historia: 12 semanas hasta 2026-11-27 (420 filas producto-día), 5 productos
- Reproducir: `python -m cba.cli sintetico && python -m cba.cli eval` (o `make eval`)

## 1. Pronóstico de demanda (origen móvil, últimas 4 semanas)

140 casos producto-día por método (4 ventanas de 7 días, mismos casos para los tres). WAPE = suma de errores absolutos / ventas reales (menor es mejor). MASE < 1 = mejor que el naive estacional dentro de la muestra.

| Método | WAPE (1 día) | MASE (1 día) | WAPE (1-7 días) | MASE (1-7 días) |
|---|---|---|---|---|
| AutoETS (IA, statsforecast) | 48.3 % | 1.63 | 36.3 % | 0.82 |
| SeasonalNaive (s=7) | 45.5 % | 1.58 | 41.2 % | 0.93 |
| Promedio móvil 4 sem. mismo día (tradicional) | 41.2 % | 1.37 | 34.5 % | 0.78 |

**El mejor WAPE a 1-7 días es Promedio móvil 4 sem. mismo día (tradicional), no la IA (AutoETS).** Con esta historia, un promedio simple del mismo día ya captura casi toda la señal; la diferencia entre métodos es pequeña frente al ruido de la demanda.

WAPE por producto (1-7 días):

| Producto | AutoETS | SeasonalNaive | Promedio móvil |
|---|---|---|---|
| PROD-01 | 30.1 % | 35.9 % | 29.6 % |
| PROD-02 | 64.7 % | 77.0 % | 67.2 % |
| PROD-03 | 43.3 % | 41.1 % | 34.5 % |
| PROD-04 | 27.3 % | 30.3 % | 26.3 % |
| PROD-05 | 45.2 % | 57.2 % | 45.7 % |

## 2. Políticas de compra (simulación día a día)

28 días (2026-10-27 a 2026-11-23), 12 insumos, misma demanda real para las tres políticas. Cada día se decide con el pronóstico hecho con la historia hasta ese día (sin ver el futuro). Totales sumados sobre todos los insumos.

| Métrica | Regla tradicional (min-max, sin pronóstico) | Compra con promedio móvil 4 sem. (sin IA) | IA (AutoETS + compra por vida útil) | Mejor |
|---|---|---|---|---|
| Quiebres (insumo-día con faltante) | 92 | 1 | 1 | empate |
| Faltante valorizado (Bs) | 2127.46 | 10.80 | 10.80 | empate |
| Merma por vencimiento (Bs) | 0.00 | 749.66 | 669.47 | Regla tradicional (min-max, sin pronóstico) |
| Capital promedio inmovilizado (Bs) | 181.66 | 1012.10 | 977.15 | Regla tradicional (min-max, sin pronóstico) |
| Costo de compras (Bs) | 8314.88 | 11942.03 | 11795.85 | Regla tradicional (min-max, sin pronóstico) |
| Pedidos emitidos | 213 | 323 | 324 | n/a |

Nota: menor es mejor en todas las filas, pero no son comparables entre sí: una política puede ahorrar capital y costo comprando poco a costa de quiebres. El costo de compras no es un gasto neto (lo comprado y no usado queda en inventario).

Detalle de los insumos perecederos:

| Insumo | Política | Quiebres | Faltante (Bs) | Merma (Bs) | Capital prom. (Bs) | Compras (Bs) |
|---|---|---|---|---|---|---|
| INS-01 | Regla tradicional (min-max, sin pronóstico) | 22 | 1169.92 | 0.00 | 5.38 | 3779.40 |
| INS-01 | Compra con promedio móvil 4 sem. (sin IA) | 0 | 0.00 | 748.20 | 393.38 | 6057.08 |
| INS-01 | IA (AutoETS + compra por vida útil) | 0 | 0.00 | 669.47 | 375.81 | 5939.31 |
| INS-07 | Regla tradicional (min-max, sin pronóstico) | 4 | 16.72 | 0.00 | 5.16 | 239.68 |
| INS-07 | Compra con promedio móvil 4 sem. (sin IA) | 0 | 0.00 | 1.46 | 27.16 | 277.74 |
| INS-07 | IA (AutoETS + compra por vida útil) | 0 | 0.00 | 0.00 | 26.04 | 274.38 |
| INS-11 | Regla tradicional (min-max, sin pronóstico) | 20 | 540.00 | 0.00 | 2.96 | 702.00 |
| INS-11 | Compra con promedio móvil 4 sem. (sin IA) | 1 | 10.80 | 0.00 | 95.01 | 1321.20 |
| INS-11 | IA (AutoETS + compra por vida útil) | 1 | 10.80 | 0.00 | 92.08 | 1313.93 |

## 3. Escenario oficial (carne 440 g, naranja 500 g)

| Insumo | Stock | Regla tradicional | IA (propuesta) | Costo IA (Bs) | Costo regla (Bs) |
|---|---|---|---|---|---|
| INS-01 Carne de res (filete para apanar) | 440 g | 2560.0 g | 10866.2 g | 521.58 | 122.88 |
| INS-11 Naranja fresca para jugo | 500 g | 3500.0 g | 19304.5 g | 138.99 | 25.20 |

La IA propone, una persona aprueba; ninguna cifra la fija un modelo de lenguaje.

## 4. Supuestos y límites

- Demanda base por día: PROD-01 12, PROD-02 3, PROD-03 8, PROD-04 10, PROD-05 6; patrón semanal lun-dom 0.8/0.85/0.9/0.95/1.15/1.6/1.6; feriados x1.3; ruido binomial negativo (dispersión 8).
- Se evalúa sobre la misma distribución con la que se generó la historia: es una prueba de que el método funciona, no de que el restaurante real se comporte así.
- Plazo de entrega: 1 día (carne y frescos), 2 días (abarrotes). Vida útil: carne 3, tomate 5, naranja 7 días; los demás insumos no vencen en la simulación.
- El stock inicial es el de apertura del paquete oficial, supuesto fresco; el pedido se hace al cierre y llega al inicio del día `cierre + plazo`; FIFO.
- La regla tradicional usa la posición de inventario (existencia + pedidos en camino) para no duplicar pedidos: es un rival razonable, no un hombre de paja.
- Excluido el envase (INS-13): depende de la modalidad para llevar, que la historia sintética no modela. No se estima elasticidad precio-demanda.
- Precio de la carne sintético 46 -> 48 Bs/kg (13/11); otros insumos con el precio inicial del paquete.
