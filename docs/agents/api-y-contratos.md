# API y contratos

Base `/api`. JSON. Montos como **string decimal** ("12.52"), nunca número JS (evita errores de coma flotante en el frontend). Fechas ISO-8601 con zona `-04:00`. Errores con `{"error": {"codigo", "mensaje", "detalle"}}`.

| Método y ruta | Rol | Para qué |
|---|---|---|
| `GET /health` | — | estado API + base |
| `POST /auth/pin` | todos | login por rol con PIN → cookie httpOnly |
| `GET /menu` | mesero | productos activos con precio y área |
| `POST /pedidos` (header `Idempotency-Key`) | mesero | `{modalidad, mesa?, items:[{producto_id, cantidad}]}` → pedido con total; descuenta inventario |
| `POST /pedidos/{id}/cancelar` | admin | reverso |
| `GET /comandas?area=cocina` | cocina/barra | comandas abiertas |
| `GET /comandas/stream?area=cocina` | cocina/barra | **SSE**: eventos `comanda.creada`, `comanda.estado` |
| `PATCH /comandas/{id}` `{estado}` | cocina/barra | Pendiente → En preparación → Listo (→ Entregado por mesero) |
| `POST /precios` (implementado en F02; también en `/api/precios`) | admin | `{proveedor_id, insumo_id, precio, unidad_precio: "Bs/kg"|"Bs/g"|"Bs/u"}` → recalcula costos y devuelve los productos afectados |
| `GET /costos` (implementado en F02; también en `/api/costos`) | admin | por producto: precio, costo, margen (strings decimales); costo y margen antes/después del último cambio de precio; (F14) margen tributario |
| `GET /inventario/saldos` · `GET /inventario/kardex?insumo=` | admin | saldos, mínimos, movimientos |
| `GET /alertas?abiertas=true` · `GET /alertas/stream` | admin | alertas (SSE) |
| `GET /recomendaciones` · `POST /recomendaciones/{id}/decision` `{accion: aprobar|editar|rechazar, cambios?}` | admin | human-in-the-loop |
| `POST /ia/recomendar` `{motivo: "cambio_precio"|"alerta"|"manual"}` | admin | genera propuesta (no aplica nada) |
| `GET /ia/evaluacion` | admin | últimos resultados de `make eval` |
| `POST /demo/reset` · `POST /demo/escenario` | admin (solo modo demo) | ensayo |

## SSE
Formato `event: comanda.creada\ndata: {...}\n\n`. El cliente reconecta con `Last-Event-ID`; el servidor reenvía desde el outbox. Heartbeat cada 15 s (los proxies cortan conexiones mudas).

## Frontend
- Estado del servidor con TanStack Query; SSE invalida las queries afectadas.
- Pantallas: `/mesero` (móvil, botones grandes), `/cocina` y `/barra` (tablet/TV, tarjetas por pedido con color por estado), `/admin` (escritorio y móvil).
- Textos vía i18next (`es`, `en`). Montos con `Intl.NumberFormat('es-BO', {style:'currency', currency:'BOB'})` a partir del string.
