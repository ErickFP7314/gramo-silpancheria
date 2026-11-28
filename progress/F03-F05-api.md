# F03 + F04 + F05 (mitad API): pedidos, descuento de inventario, alertas y comandas en vivo

## Qué se construyó
- **Migración `f04`** (encadenada después de `f09`; una sola cabeza): `alerta`, `comanda`, `comanda_item`, `evento_outbox`.
- **`cba.pedidos`**: `crear_pedido` (idempotente), `cancelar_pedido` (reverso), `listar_pedidos`, `obtener_pedido`. Dominio puro en `pedidos/domain/calculo.py` (total, envases, consumo por receta).
- **`cba.inventario`**: `registrar_consumo` y `revertir_consumo` (lote con bloqueo ordenado), `saldos_detalle` y `kardex` (saldo acumulado, cursor).
- **`cba.alertas`**: `evaluar_stock_minimo` (abre, actualiza o cierra; una abierta por insumo) y `listar_alertas`.
- **`cba.comandas`**: `crear_para_pedido`, `cambiar_estado` (de uno en uno), `cancelar_de_pedido`, `listar_abiertas`.
- **`cba.shared.eventos`** (outbox) y **`cba.shared.sse`** (SSE sobre el outbox con Last-Event-ID y latido).
- **Endpoints** (con y sin `/api`): `GET /menu`, `POST /pedidos`, `GET /pedidos`, `GET /pedidos/{id}`, `POST /pedidos/{id}/cancelar`, `GET /inventario/saldos`, `GET /inventario/kardex`, `GET /alertas`, `GET /alertas/stream`, `GET /comandas`, `PATCH /comandas/{id}`, `GET /comandas/stream`, `GET /api/health`. Formas exactas en `docs/agents/api-y-contratos.md`.
- **CORS** con credenciales (`CORS_ORIGINS`), y los errores de validación también salen como `{"error": {codigo, mensaje, detalle}}`.

## La transacción del pedido (una por petición)
1. Validar todo (modalidad, mesa, productos activos, cantidades) **antes** de tomar número: un pedido inválido no gasta un número.
2. Tomar el número de la secuencia (`id` = número visible; `codigo` = `PED-101`) e insertar el pedido dentro de un SAVEPOINT (ver idempotencia).
3. Explotar recetas: insumo → receta × cantidad, en unidades base. Si es para llevar, sumar 1 `INS-13` por **plato** (las bebidas nunca).
4. `inventario.registrar_consumo`: **un solo** `SELECT ... FOR UPDATE` sobre los saldos implicados, **ordenado por insumo_id**. Con los candados tomados se lee el saldo fresco (`populate_existing`), se inserta el movimiento `consumo_venta` (append-only, con costo de reposición vigente y referencia `PED-xxx`) y se actualiza el saldo.
5. Aún con los candados, `alertas.evaluar_stock_minimo` con los saldos nuevos.
6. Comandas por área (platos → cocina, bebidas → barra; los envases van en la de cocina).
7. Justo antes del commit se escriben los eventos del outbox. Commit: entra todo o nada.

**Por qué no hay deadlocks**: todas las transacciones piden los candados de saldo en el mismo orden (por insumo_id) y el candado del outbox es siempre el último. Nadie espera a alguien que lo espera a él.
**Por qué cuadra con concurrencia**: en READ COMMITTED, `SELECT ... FOR UPDATE` espera al que tiene la fila y luego devuelve la versión ya confirmada. Tres pedidos simultáneos se ordenan solos en el candado y suman igual que en serie. Una prueba retiene el saldo de la carne en otra conexión, comprueba en `pg_stat_activity` que los **tres** pedidos esperan a la vez ese candado y, al soltarlo, el resultado es 440 g exactos.
**Stock negativo**: se permite (D07). Se registra y la alerta lo muestra; nunca se bloquea una venta.

## Idempotencia
- `Idempotency-Key` es obligatoria (400 `falta_clave`) y es UNIQUE en `pedido`.
- Si la clave ya existe, se devuelve el pedido original con **200** y no se toca nada.
- Si dos peticiones con la misma clave llegan juntas, la segunda espera en el índice único hasta que la primera hace commit. Recibe la violación dentro de un SAVEPOINT, la atrapa y devuelve el pedido ganador. Prueba: 5 hilos con la misma clave dan un 201, cuatro 200 y un solo descuento.

## Alertas
- Regla pura (`alertas/domain/regla.py`): saldo < mínimo y sin alerta abierta → abrir; ya abierta → actualizar `cantidad`; saldo ≥ mínimo con alerta abierta → cerrar.
- Se evalúa con los candados del saldo tomados, así que dos pedidos no pueden evaluar el mismo insumo a la vez. Además hay un índice único parcial `(tipo, insumo_id) WHERE abierta` y el INSERT usa `ON CONFLICT DO NOTHING`.
- Cancelar un pedido inserta movimientos `reverso_venta` (nunca borra; el trigger lo impediría). La alerta se cierra si el saldo vuelve al mínimo, o se actualiza si sigue por debajo. Cancelar dos veces no revierte dos veces. Un pedido histórico (PED-098..100) responde 409: no descontó inventario.

## Outbox, SSE y latido
- `shared.eventos.publicar()` solo encola en la sesión. Un gancho `before_commit` toma `pg_advisory_xact_lock` e inserta los eventos. Por eso **el orden de los id es el orden de commit**, y un lector que avanza con `id > último` nunca salta el evento de una transacción lenta. Si la transacción se revierte, no queda evento (hay prueba).
- Canales: `comandas.cocina`, `comandas.barra`, `alertas`. Eventos: `comanda.creada` y `comanda.estado` (la comanda completa), `alerta.creada`, `alerta.actualizada` y `alerta.cerrada`.
- `GET /comandas/stream?area=` lee el outbox cada 0.5 s (`SSE_POLL_S`). Sin `Last-Event-ID` empieza desde el último evento (el cliente ya pidió el estado por GET). Con `Last-Event-ID: N` reenvía todo lo posterior a N.
- Primer byte inmediato (`: conectado` + `retry: 2000`) para que el proxy entregue las cabeceras. Latido `: latido` cada 15 s (`SSE_HEARTBEAT_S`). Cabeceras `Cache-Control: no-cache`, `X-Accel-Buffering: no`, `text/event-stream`. Si un túnel retiene el flujo, la web pasa sola a `GET /comandas` cada 2 s, y esa lista siempre está completa.

## Cómo correr el escenario a mano
```bash
CBA_DB_PORT=5437 docker compose -p cba-core -f infra/docker-compose.yml up -d db
export DATABASE_URL=postgresql+psycopg://cba:cba_local@127.0.0.1:5437/cba
cd apps/api && uv run alembic upgrade head && uv run python -m cba.cli seed
uv run uvicorn cba.main:app --port 8004 &
API=http://127.0.0.1:8004/api
curl -N "$API/comandas/stream?area=cocina" &          # deja abierto el SSE
curl -XPOST $API/precios -H 'content-type: application/json' \
  -d '{"insumo_id":"INS-01","proveedor_id":"PROV-01","precio":"56.00","unidad_precio":"Bs/kg"}'
curl -XPOST $API/pedidos -H 'content-type: application/json' -H 'Idempotency-Key: demo-101' \
  -d '{"modalidad":"mesa","mesa":3,"items":[{"producto_id":"PROD-01","cantidad":6},{"producto_id":"PROD-04","cantidad":4}]}' &
curl -XPOST $API/pedidos -H 'content-type: application/json' -H 'Idempotency-Key: demo-102' \
  -d '{"modalidad":"llevar","items":[{"producto_id":"PROD-01","cantidad":4},{"producto_id":"PROD-03","cantidad":4},{"producto_id":"PROD-05","cantidad":2}]}' &
curl -XPOST $API/pedidos -H 'content-type: application/json' -H 'Idempotency-Key: demo-103' \
  -d '{"modalidad":"mesa","mesa":1,"items":[{"producto_id":"PROD-03","cantidad":2},{"producto_id":"PROD-04","cantidad":2},{"producto_id":"PROD-05","cantidad":2}]}' &
wait
curl $API/inventario/saldos ; curl "$API/alertas?abiertas=true" ; curl "$API/comandas?area=cocina"
```
Resultado real (28-nov): totales 208.00, 216.00 y 80.00; 8 envases; saldos INS-01 440, INS-02 3440, INS-03 3720, INS-04 44, INS-05 1550, INS-06 24, INS-07 1820, INS-08 1580, INS-09 470, INS-10 3500, INS-11 500, INS-12 44, INS-13 92; alertas solo INS-01 (440 < 1500) e INS-11 (500 < 2000). Con pedidos simultáneos el **número** sigue el orden de llegada (en esa corrida el de para llevar salió 103). Para que el de para llevar sea el #102 en la demo, envíalos uno tras otro.

## Pruebas
- `uv run pytest -q`: 152 pasan, 0 omitidas (incluye F07-F10 de main).
- `tests/test_escenario_oficial.py`: escenario completo sin skip. Incluye la recomendación «propuesta» para INS-01, con la plantilla determinista y sin red, que no toca inventario ni precios. Cinco rondas desde cero dan resultados idénticos.
- `tests/test_f04_inventario.py`: propiedad (hypothesis), reverso, stock negativo, alerta única, N pedidos en paralelo = en serie, y prueba del candado compartido.
- `tests/test_f03_pedidos.py` y `tests/test_f05_comandas.py`: idempotencia (también en paralelo), validación, CORS, transiciones, outbox, y SSE contra un uvicorn real (Last-Event-ID, latido, cabeceras).
- Las verificaciones de F03 y F05 en `features.json` son Playwright (`apps/web`): le tocan a la mitad web.

## Pendiente
- Login por PIN y roles (`/auth/pin`): ningún endpoint pide rol todavía.
- Una `Idempotency-Key` repetida con otro cuerpo devuelve el pedido original (no compara el cuerpo).
- La pantalla debe tratar `estado: "cancelada"` (evento `comanda.estado`) como `entregado`, es decir, sacarla de la lista.
- `GET /health` responde `{status, db}`; el tipo `Salud` de la web espera `{estado, base}` (no se cambió para no romper F00).

## Cómo explicarlo al jurado
- **«¿Cómo evitan que tres pedidos simultáneos descuadren el inventario?»** Cada pedido es UNA transacción que bloquea las filas de saldo que va a tocar, siempre en el mismo orden (por código de insumo). Los tres esperan su turno en ese candado y suman igual que en serie: la carne queda en 440 g exactos. Lo probamos reteniendo el candado y viendo a los tres esperando a la vez.
- **El stock nunca se edita a mano**: solo cambia con movimientos de kardex que no se pueden borrar ni modificar. Cancelar crea el movimiento contrario, así que el saldo siempre es la suma de su historia.
- **Reenviar no duplica**: cada pedido lleva una clave de idempotencia. Si la red falla y el mesero reintenta, recibe el mismo pedido #101, sin un segundo descuento.
- **Alerta una sola vez**: al cruzar el mínimo se abre una alerta por insumo (carne y naranja en el caso), se actualiza mientras siga baja y se cierra sola al reponer. Nunca se bloquea una venta: el stock negativo se permite y queda alertado.
- **Cocina y barra en vivo**: cada pedido se parte por área, y cada pantalla recibe lo suyo en menos de un segundo por SSE. Si se corta, al reconectar recibe lo que se perdió (Last-Event-ID), y si un túnel no deja pasar SSE, la pantalla consulta cada 2 s.
- **Nada se anuncia si no ocurrió**: los eventos se guardan en la misma transacción que el pedido. Si algo falla, no hay comanda fantasma en la cocina.
