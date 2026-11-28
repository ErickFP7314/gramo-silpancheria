# Historia sintética

Todos los CSV de esta carpeta son **SINTÉTICOS**: columna `origen=sintetico` en cada fila. No son ventas reales de ningún restaurante y no deben presentarse como tales (AGENTS.md, regla 4).

| Archivo | Contenido |
|---|---|
| `ventas_sinteticas.csv` | 12 semanas (05/09 a 27/11/2026) de platos vendidos por producto y día; `es_feriado` marca feriados de Bolivia y el 14 de septiembre |
| `mermas_sinteticas.csv` | Mermas derivadas de las 6 del paquete oficial (`07_mermas.csv`) |
| `precios_sinteticos.csv` | Trayectoria de la carne 46 -> 48 Bs/kg (extiende el historial oficial hacia atrás) |

Se regeneran con `python -m cba.cli sintetico` (o `make sintetico`), semilla 20261128. La misma semilla produce los mismos archivos byte a byte; hay una prueba que lo exige. Supuestos: `SUPUESTOS.md`.
