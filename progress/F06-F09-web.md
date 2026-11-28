# F06 y F09 (mitad web): panel del administrador y recomendación con aprobación humana

## Qué se construyó
- `/admin` con pestañas en la barra cobalto (`/admin?pestana=costos|inventario|compras|evaluacion`; las pestañas viajan en la consulta porque el build usa `base: './'` para Capacitor y con rutas anidadas los recursos relativos dejan de cargar). Insignias amarillas: alertas abiertas en Inventario y propuestas en Compras e IA.
- **Resumen**: ventas del día y pedidos (suma de `GET /pedidos?limite=100` del día, en Decimal exacto), alertas abiertas (SSE con respaldo por consulta cada 3 s, indicador En vivo / Consultando cada 3 s), aviso amarillo del último cambio de precio, tabla de márgenes con platito, costo antes → después y chip de delta (locoto si baja), rieles de stock (locoto bajo mínimo, cobalto si no; marca del mínimo) y pedidos recientes.
- **Costos**: formulario «Registrar precio de proveedor» (`POST /precios`, así se sube la carne de 48 a 56 en vivo) y la tabla de márgenes con la receta desplegable por producto.
- **Inventario**: saldos como rieles y kardex por insumo (tabla).
- **Compras e IA**: bandeja de recomendaciones, regla de siempre frente a la propuesta de Gramo, explicación con chip de fuente (`llm`, `local`, `plantilla`), opciones de precio (28 / 30 / 31) con platito y margen, y Aprobar / Editar (cantidad en línea) / Rechazar con confirmación dentro de la página (sin `window.confirm`), más línea de auditoría (quién y cuándo). Chip «Ejemplo sintético» donde el origen es sintético.
- **Evaluación**: tabla genérica (columnas y filas vienen del backend) etiquetada «Datos sintéticos».
- Piezas: `components/Platito.tsx` (SVG, arcos con `style={{stroke:'var(--token)'}}`, título localizado), `components/AdminPiezas.tsx`, `lib/useAdmin.ts` (consultas y SSE de alertas), `lib/useFormato.ts`, `lib/decimal.ts` ampliado (producto decimal, resta, porcentaje HALF_UP).
- Todo con i18n ES/EN, solo tokens, foco visible, objetivos de 44 px y movimiento reducido por la regla global.

## Simulador (`src/api/mock.ts` + `mock-datos.ts`)
- Recetas, precios y mínimos del paquete oficial. Los costos se calculan en Decimal exacto (9,545 y 10,425 se redondean al presentar: 9,55 y 10,43). Subir la carne de 48 a 56 deja los márgenes en 55,3 / 51,4 / 52,6 y los costos 12,52 / 17,00 / 10,43.
- `POST /pedidos` descuenta stock por receta (más el envase por plato para llevar) con movimientos de kardex y abre alertas al cruzar el mínimo. Con los tres pedidos del escenario quedan exactamente INS-01 (440 g) e INS-11 (500 g); los otros 11 insumos no alertan. El saldo final coincide con `evals/escenario_oficial.json`.
- Hay una recomendación enlatada en estado `propuesta` (INS-01); sus cifras se recalculan en vivo con el stock y el precio vigentes (tras el escenario: regla 2 560 g, Gramo 4 220 g = 3 160 de pronóstico + 1 500 de mínimo − 440 de stock).
- El texto de explicación del simulador es de plantilla (`explicacion_fuente: "plantilla"`): no se finge un LLM. Los números de evaluación y pronóstico son de ejemplo y van con `origen: "sintetico"`.
- Interruptor de pruebas existente: `gramo-mock-sse=off` también fuerza el sondeo de alertas.

## Contrato que consume la UI (para el backend)
- `GET /api/costos` → `[{producto_id, nombre, precio, costo, margen, costo_antes?, margen_antes?, insumos?:[{insumo_id, nombre, cantidad, unidad, costo}]}]`. `margen` es porcentaje con 1 decimal ("55.3"). Si faltan `costo_antes`/`margen_antes` no hay delta; si falta `insumos` el platito solo dibuja el borde.
- `POST /api/precios` `{proveedor_id, insumo_id, precio:"56.00", unidad_precio:"Bs/kg"}` → 201 (la UI solo mira el estado y vuelve a pedir `/costos`).
- `GET /api/inventario/saldos` → `[{insumo_id, nombre, unidad, cantidad, minimo, bajo_minimo}]`.
- `GET /api/inventario/kardex?insumo=INS-01` → `[{id, insumo_id, tipo, cantidad (con signo), saldo, referencia|null, creado_en}]`, el más nuevo primero. `tipo` conocido: `saldo_inicial|venta|envase|compra|merma|ajuste`; otro valor se muestra tal cual.
- `GET /api/alertas?abiertas=true` → `[{id, insumo_id, nombre, unidad, cantidad, minimo, abierta, creada_en}]`. `GET /api/alertas/stream`: SSE con `event: alerta.creada` y la alerta completa en `data`.
- `GET /api/pedidos?limite=100` → `Pedido[]` (ya existente); ventas de hoy = suma de `total` de los del día (zona America/La_Paz).
- `GET /api/ia/compra-sugerida?insumo=INS-01` → `{insumo, nombre?, unidad?, stock, minimo, regla:{cantidad, costo, explicacion_corta}, ia:{cantidad, costo, pronostico, vida_util_dias}, precios:[{precio, margen, etiqueta}], origen}`. `etiqueta`: `actual|intermedio|recupera_margen`. La primera opción es el precio vigente: la UI lo usa para elegir el producto del platito (el contrato no trae `producto_id`).
- `GET /api/recomendaciones` → `[{id, insumo_id, nombre, motivo, estado:"propuesta|aprobada|editada|rechazada", creada_en, compra?:(CompraSugerida), explicacion, explicacion_fuente:"llm|local|plantilla", decidida_por?, decidida_en?, cambios?:{cantidad}, resultado?:{cantidad, costo}}]`. Si falta `compra`, la UI llama a `compra-sugerida?insumo=`.
- `POST /api/ia/recomendar` `{motivo:"cambio_precio|alerta|manual"}` → 201 con la `Recomendacion`.
- `POST /api/recomendaciones/{id}/decision` `{accion:"aprobar|editar|rechazar", cambios?:{cantidad:"3000"}}` → la `Recomendacion` actualizada; 409 si ya estaba decidida.
- `GET /api/ia/evaluacion` → `{generado_en, origen, columnas:[{clave, etiqueta}], filas:[{<clave>: valor}]}`. Las claves `metodo, wape, mase, quiebres, merma_bs` tienen etiqueta traducida; otras usan `etiqueta`.

## Verificación
- `npm run lint`, `npm run typecheck`, `npm run build`: sin errores (2 avisos de fast-refresh en `Shells.tsx`, heredados del patrón de exportar el hook de pestañas).
- `npx playwright test`: 76 de 76 en mobile y desktop (los 50 anteriores más `f06-admin` y `f09-recomendacion`).
- `playwright.config.ts` admite `E2E_PORT` para correr varias copias de trabajo a la vez sin compartir el servidor del puerto 4173.
- Capturas en `apps/web/docs-capturas/admin-resumen-*.png` y `admin-compras-*.png` (claro y oscuro), con `scripts/capturas-f06-f09.ts`.

## Pendiente
- Probar contra el backend real (nombres de campos de `/costos`, `/alertas/stream`, `/recomendaciones`) y ajustar si difieren.
- El «último cambio de precio» no tiene ruta propia: el aviso se deduce de `/costos` (costo antes distinto de costo) y recuerda el insumo y el precio solo si se registró desde este navegador.
- Las opciones de precio no se aplican desde esta pantalla (por regla 3, cambiar un precio de venta es otra decisión humana); solo muestran el margen.
- Historial de precios por insumo (F06 lo menciona): no hay ruta en el contrato y no se mostró.
- Login por PIN: `decidida_por` lo pone el backend.

## Cómo explicarlo al jurado
- "La IA propone y una persona decide: cada recomendación nace en estado Propuesta y solo pasa a Aprobada, Editada o Rechazada cuando el administrador confirma en pantalla; queda quién y cuándo."
- "Nada se compra solo: aprobar solo registra la decisión. Editar permite corregir la cantidad y queda marcado como edición, no como aprobación de Gramo."
- "El modelo de lenguaje solo redacta. Las cifras (cantidades, costos, márgenes, pronóstico) las calcula el código determinista y viajan en campos estructurados; la pantalla imprime esos campos y lo dice: «Gramo calculó las cifras; el texto solo las explica»."
- "Cada explicación muestra de dónde viene: modelo en línea, modelo local o plantilla determinista. Si el modelo falla, se ve la versión determinista, no un texto inventado."
- "Lo sintético se rotula siempre: el pronóstico y la evaluación llevan «Ejemplo sintético» o «Datos sintéticos»; nunca se presentan como ventas reales."
- "El platito dibuja el costo como un plato: los arcos de colores son de qué se compone (carne, papa, arroz, huevo, sarza) y el borde azul es el margen que queda. Cuando la carne sube de 48 a 56, el borde se adelgaza: 59,3 → 55,3 % en el Clásico."
- "En vivo: se registra el precio de la carne, se envían los tres pedidos y aparecen solo dos alertas, carne 440 g y naranja 500 g, junto a la propuesta de Gramo frente a la regla de siempre."
