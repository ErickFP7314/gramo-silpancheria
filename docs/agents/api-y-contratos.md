# API y contratos

Base `/api`. JSON. Montos como **string decimal** ("12.52"), nunca número JS (evita errores de coma flotante en el frontend). Fechas ISO-8601 con zona `-04:00`. Errores con `{"error": {"codigo", "mensaje", "detalle"}}`.

| Método y ruta | Rol | Para qué |
|---|---|---|
| `GET /health` | — | estado API + base |
| `POST /auth/pin` | todos | login por rol con PIN → cookie httpOnly |
| `GET /menu` | mesero | productos activos con precio y área |
| `POST /pedidos` (header `Idempotency-Key`) | mesero | `{modalidad, mesa?, items:[{producto_id, cantidad}]}` → pedido con total; descuenta inventario |
| `POST /pedidos/{id}/cancelar` | admin | reverso |
| `GET /pedidos?limite=20` · `GET /pedidos/{id}` (F03) | mesero/admin | pedidos, el más nuevo primero (`limite` hasta 200) |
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

## Formas implementadas (F03-F05, detalle en `progress/F03-F05-api.md`)
- `GET /menu` → `[{id:"PROD-01", nombre, precio:"28.00", area:"cocina"|"barra", categoria}]`.
- `POST /pedidos` body `{modalidad:"mesa"|"llevar" (acepta "para_llevar"), mesa?, items:[{producto_id, cantidad}]}`; sin `Idempotency-Key` → 400 `falta_clave`; 201 al crear y 200 con el mismo pedido si la clave se repite.
  `Pedido = {id:101, codigo:"PED-101", modalidad, mesa|null, estado, total:"208.00", envases, creado_en, items:[{producto_id, nombre, cantidad, precio_unitario, subtotal}]}`; `estado` = el menos avanzado de sus comandas, o `cancelado`. El id es el número visible: el primer pedido tras la apertura es 101; con pedidos simultáneos el número sigue el orden de llegada.
- `Comanda = {id, pedido_id, area, estado, modalidad, mesa|null, envases, creado_en, actualizado_en, items:[{producto_id, nombre, cantidad}]}`. `PATCH` avanza un paso (repetir el estado actual es no-op 200; saltar o retroceder → 409 `transicion_invalida`). Al cancelar un pedido sus comandas abiertas pasan a `cancelada` y se emite `comanda.estado` (la pantalla debe sacarla como si fuera `entregado`).
- `GET /inventario/saldos` → `[{insumo_id, nombre, unidad, cantidad:"440", minimo:"1500", bajo_minimo, actualizado_en}]`.
- `GET /inventario/kardex?insumo=&limite=200&antes_de=<id>` → lista del más nuevo al más viejo `[{id, insumo_id, tipo:"saldo_inicial"|"venta"|"envase"|"compra"|"merma"|"ajuste", tipo_kardex, cantidad:"-840", saldo:"1660", referencia:"PED-101"|null, costo_unitario, origen, creado_en}]`. Un reverso es `venta` con cantidad positiva (`tipo_kardex: reverso_venta`).
- `GET /alertas?abiertas=true|false` → `[{id, tipo, insumo_id, nombre, unidad, cantidad, minimo, abierta, creada_en, actualizada_en, cerrada_en}]`. SSE `/alertas/stream`: `alerta.creada`, `alerta.actualizada`, `alerta.cerrada`.
- CORS con credenciales para `CORS_ORIGINS` (por defecto `http://localhost:5173,http://localhost:4173`).

## SSE
Formato `event: comanda.creada\ndata: {...}\n\n`. El cliente reconecta con `Last-Event-ID`; el servidor reenvía desde el outbox. Heartbeat cada 15 s (los proxies cortan conexiones mudas).

## Frontend
- Estado del servidor con TanStack Query; SSE invalida las queries afectadas.
- Pantallas: `/mesero` (móvil, botones grandes), `/cocina` y `/barra` (tablet/TV, tarjetas por pedido con color por estado), `/admin` (escritorio y móvil).
- Textos vía i18next (`es`, `en`). Montos con `Intl.NumberFormat('es-BO', {style:'currency', currency:'BOB'})` a partir del string.
