# Arquitectura (para agentes)

Monolito modular con puertos y adaptadores. Un proceso API (FastAPI), una base (PostgreSQL 17), un frontend (React PWA), servicios de soporte opcionales (Mosquitto, Ollama).

```
[Mesero PWA] --POST /pedidos--> [API] --txn--> [PostgreSQL]
[Cocina/Barra] <--SSE-- [API] <-- outbox/LISTEN -- (eventos)
[Admin] <--> [API: costeo, alertas, recomendaciones]
[Balanzas ESP32] --MQTT--> [Mosquitto] --> [API: ingesta iot] --> conteos físicos
[API: ia] --tools--> pronóstico (statsforecast) / compras / costeo  --texto--> LLM (GLM-4.7-Flash en Workers AI | Ollama local | plantilla)
```

## Módulos (`apps/api/src/cba/`)
| Módulo | Responsabilidad | Expone |
|---|---|---|
| `catalogo` | productos, insumos, recetas, unidades | `obtener_receta`, `listar_menu` |
| `compras` | proveedores, precios históricos, precio vigente | `registrar_precio`, `precio_vigente` |
| `inventario` | saldos, kardex append-only, conteos | `registrar_consumo`, `registrar_compra`, `registrar_merma`, `ajustar_por_conteo`, `saldo` |
| `pedidos` | pedidos, ítems, totales, idempotencia | `crear_pedido`, `cancelar_pedido` |
| `comandas` | separar por área, estados, SSE | `stream(area)`, `cambiar_estado` |
| `costeo` | costo de receta, márgenes, antes/después | `costo_producto`, `tabla_margenes` |
| `alertas` | stock mínimo, margen bajo, sin duplicados | `evaluar`, `abiertas` |
| `ia` | pronóstico, compras, precio, LLM, evaluación | `recomendar`, `evaluar_politicas` |
| `iot` | ingesta MQTT, lecturas, conciliación | `ingestar`, `conteos_pendientes` |
| `contabilidad` | margen tributario, CPP, asientos (could) | — |
| `auditoria` | quién aprobó qué y cuándo | `registrar` |
| `shared` | dinero, unidades, db, eventos, config | libre para todos |

## Capas dentro de cada módulo
- `domain/`: entidades y reglas puras (Decimal, sin I/O). Se prueba sin base de datos.
- `application/`: casos de uso; orquesta transacciones; define puertos (Protocol).
- `infra/`: SQLAlchemy, clientes LLM, MQTT.
- `http/`: routers FastAPI y esquemas Pydantic.
Dirección de dependencias: http → application → domain; infra implementa puertos de application/domain.

## Comunicación entre módulos
- Llamada síncrona a la API pública (`from cba.inventario import registrar_consumo`) dentro de la misma transacción cuando debe ser atómico (pedido + descuento).
- Evento en tabla `evento_outbox` para lo que puede ir después (comandas SSE, recálculo de alertas, recomendaciones). Un despachador en proceso lo publica.

## Reglas verificadas por `harness/check_arch.py`
dinero-sin-float · sin-round-nativo · dominio-sin-infraestructura · modulos-por-api-publica · stock-solo-en-inventario · ia-no-ejecuta · sin-print · sin-console-log · sin-html-crudo · csv-fuera-de-lugar · secreto-en-repo
