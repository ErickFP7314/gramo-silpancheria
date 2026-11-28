# F03 y F05 (mitad web): mesero y estaciones de cocina y barra

## Qué se construyó
- `src/api/client.ts`: cliente tipado según `docs/agents/api-y-contratos.md`. Montos como string decimal, `Idempotency-Key` en `POST /pedidos`, y `abrirFlujoComandas` (SSE).
- `src/api/mock.ts`: simulador en el navegador del mismo contrato, sembrado con el menú oficial (`data/oficial/01_menu.csv`).
- `/mesero` (`src/routes/Mesero.tsx`): Mesa N o Para llevar, platito de color por producto, botones de 44 px, total en vivo con el formato del idioma, envases (1 por plato para llevar, las bebidas no), enviar con estados cargando, deshabilitado y error, confirmación con número y estado, y lista de pedidos recientes con estado.
- `/cocina` y `/barra` (`src/routes/Estacion.tsx`): columnas Pendiente, En preparación y Listo, un toque por transición (Listo pasa a Entregado y sale de la pantalla), tipografía grande, insignia de para llevar, envases, «hace N min», indicador de conexión y estados vacíos.
- `src/lib/useComandas.ts` (SSE con respaldo por consulta), `src/lib/decimal.ts` (suma y producto exactos sobre strings), `src/components/EstadoChip.tsx` (color, ícono y texto).
- Textos en `es.json` y `en.json`; solo tokens de color; el movimiento respeta `prefers-reduced-motion` por la regla global.

## Cómo funciona el simulador y cómo pasar a la API real
- Se activa con `VITE_API_MOCK=1` en el build o en `npm run dev`. Sin esa variable, la API real es el valor por defecto (`VITE_API_URL`, por defecto `http://localhost:8000`).
- El estado vive en `localStorage['gramo-mock-db']`, así que `/mesero`, `/cocina` y `/barra` en pestañas distintas ven lo mismo. Los eventos del «SSE» viajan por `BroadcastChannel`. El primer pedido es el #101.
- Interruptores para pruebas (localStorage): `gramo-mock-sse=off` hace fallar el flujo (obliga al sondeo) y `gramo-mock-fallo=pedido` hace que `POST /pedidos` responda 503.
- Playwright construye con el simulador (`VITE_API_MOCK=1`) para que las verificaciones de `features.json` corran sin backend. Con la API real: `E2E_API_MOCK=0 npx playwright test`.
- Para pasar a la real: no definir `VITE_API_MOCK`, definir `VITE_API_URL` si la API no está en `:8000`. La API real necesita CORS con credenciales para el origen web y el login por PIN (`/auth/pin`), que esta UI aún no hace.

## SSE y respaldo por consulta
- Al montar la pantalla se consulta `GET /comandas?area=` y se abre `GET /comandas/stream?area=`. Los eventos `comanda.creada` y `comanda.estado` traen la comanda completa y se aplican a la caché de TanStack Query.
- Se pasa a consultar cada 2 s cuando el flujo falla (`onerror`), se cierra, o no abre en 4 s (un túnel de Cloudflare puede retenerlo). Si el navegador dejó de reintentar, se vuelve a intentar el SSE cada 15 s. Al reabrir el flujo se refresca la lista, para no perder lo ocurrido mientras tanto.
- El indicador muestra En vivo, Consultando cada 2 s, Conectando o Sin conexión.

## Contrato que espera la UI (para el backend)
- `GET /api/menu` devuelve `[{id:"PROD-01", nombre, precio:"28.00", area:"cocina"|"barra"}]`.
- `POST /api/pedidos` con `Idempotency-Key` recibe `{modalidad:"mesa"|"llevar", mesa?:number, items:[{producto_id:"PROD-01", cantidad:6}]}`. Responde 201 con un `Pedido`; un reenvío con la misma clave responde 200 con el mismo pedido.
  - `Pedido = {id:101, modalidad, mesa:number|null, estado, total:"208.00", envases:number, creado_en:ISO, items:[{producto_id, nombre, cantidad, precio_unitario, subtotal}]}`.
  - `estado` es el menos avanzado de sus comandas.
- `GET /api/pedidos?limite=20` es una ruta que se añadió al contrato (no estaba en la tabla): devuelve `Pedido[]`, el más nuevo primero. La usa la lista de pedidos recientes del mesero.
- `GET /api/comandas?area=cocina|barra` devuelve las abiertas (no entregadas): `Comanda = {id, pedido_id, area, estado, modalidad, mesa:number|null, envases:number, creado_en, items:[{producto_id, nombre, cantidad}]}`. `envases` es mayor que 0 solo en la comanda de cocina de un pedido para llevar.
- `GET /api/comandas/stream?area=` es SSE con `event: comanda.creada` y `event: comanda.estado`. El dato es la `Comanda` completa en JSON. Debe enviar las cabeceras `Cache-Control: no-cache` y `X-Accel-Buffering: no`.
- `PATCH /api/comandas/{id}` con `{estado}` devuelve la `Comanda`. Los estados son `pendiente`, `en_preparacion`, `listo` y `entregado`, siempre de uno en uno; una transición inválida responde 409.
- Errores: `{error:{codigo, mensaje, detalle}}`. Un 4xx en el envío del pedido se muestra como «pedido no válido», y cualquier otro fallo como «reintenta, no se duplicará».

## Verificación
- `npm run lint`, `npm run typecheck`, `npm run build`: sin errores.
- `npx playwright test`: 50 de 50 en mobile y desktop (F00, F13, F20, F03 y F05).
- Capturas en `apps/web/docs-capturas/` (`mesero-pedido-*.png`, `cocina-comandas-*.png`); se generan con `scripts/capturas-f03-f05.ts` sobre un preview con el simulador.

## Pendiente
- Login por PIN y roles (`/auth/pin`); la UI no lo usa todavía.
- El mesero no elige «Entregado»: eso lo hace la estación al tocar el botón de Listo.
- Probar contra el backend real cuando exista (CORS, SSE tras el túnel).

## Cómo explicarlo al jurado
- "El pedido #101 del caso oficial se arma en el celular con toques grandes: 6 Clásicos y 4 Jugos dan 208,00 Bs, y en inglés 208.00; el total se calcula sobre decimales exactos, sin números flotantes."
- "Para llevar, la pantalla cuenta el envase de cada plato por su cuenta: el pedido #102 muestra 8 envases y las bebidas no consumen ninguno."
- "Cada pedido se parte solo: los platos van a Cocina y las bebidas a Barra, y cada pantalla recibe únicamente lo suyo, en tiempo real."
- "La comanda avanza Pendiente, En preparación, Listo con un toque; el mesero ve el estado de su pedido sin preguntar."
- "Si el túnel corta el SSE, la pantalla pasa sola a consultar cada 2 s y lo muestra en un indicador; no se pierde ninguna comanda."
- "Reenviar un pedido tras un corte de red no lo duplica: lleva una clave de idempotencia."
