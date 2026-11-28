# F09 (backend): recomendación explicada con aprobación humana

Módulo `cba.ia`. Migración `f09` (down_revision `f02`; el merge con la otra rama lo agrega el orquestador). Tablas `recomendacion` y `recomendacion_auditoria` (sin FK a otros módulos).

## Cadena de proveedores
Puerto `LlmClient` (`cba/ia/domain/llm.py`) con adaptadores en `cba/ia/infra/llm.py`:
- `WorkersAiLlm`: REST de Cloudflare, `@cf/zai-org/glm-4.7-flash`, Bearer `CF_API_TOKEN`, cuenta `CF_ACCOUNT_ID`, `max_tokens`, `chat_template_kwargs.enable_thinking=false`, timeout 12 s. Lee `result.choices[0].message.content`; `null` o vacío cuenta como fallo.
- `OllamaLlm`: `http://localhost:11434/api/chat`, modelo `OLLAMA_MODEL` (por defecto `qwen3.5:4b`), `think=false`, `stream=false`, `format=json`.
- `PlantillaLlm`: texto determinista ES/EN armado con los números. Nunca falla.
- `FakeLlm`: pruebas (respuesta fija, excepción o función del payload).
- `LLM_PROVIDER`: `workers_ai` (workers_ai → ollama → plantilla), `ollama` (ollama → plantilla), `plantilla`. Sin credenciales, Workers AI falla sin salir a la red. Las credenciales solo se leen de variables de entorno y nunca se registran.
- Fuente guardada: `llm` (Workers AI o fake), `local` (Ollama), `plantilla`.
- Falla de transporte o JSON inválido: pasa al siguiente proveedor. Número inventado: se descarta el texto y se usa la plantilla directo, con aviso.

## Prompt
`apps/api/src/cba/ia/prompts/recomendacion_v1.md` (versionado en el repo; la versión se guarda en `prompt_version`). El LLM recibe SOLO el payload numérico en JSON y devuelve `{resumen, opciones:[{titulo, accion, justificacion, riesgo}], recomendada, advertencias}`, validado con Pydantic (`recomendada` debe ser el título de una opción), en el idioma pedido (`es`/`en`). La explicación se genera al crear la recomendación, no al abrir la página.

## Guardia numérica
`cba/ia/domain/guardia.py`. Extrae cada número de todos los textos del LLM y exige que exista (tolerancia 0,01) entre los números del payload (todas sus hojas, incluyendo fechas e ids). Entiende `1 500,50` y `1,500.50`; una cifra ambigua como `1,500` pasa si alguna de sus lecturas (1500 o 1,5) coincide. Si falla: texto descartado, `explicacion_fuente='plantilla'` y `aviso` visible.

## Humano en el circuito
- `POST /ia/recomendar` crea recomendaciones de compra en `propuesta` (INS-01 e INS-11, o el insumo dado; las opciones de precio van dentro del mismo registro) y devuelve UNA: la del insumo pedido (INS-01 por defecto). Usa `compra_sugerida` de F08 con el stock y los precios actuales.
- `POST /recomendaciones/{id}/decision` con `aprobar|editar|rechazar`, `cambios` (obligatorio y validado al editar: `cantidad` en compra, `precio` en precio) y `quien` (por defecto `admin`). Solo se decide una vez (409 si ya está decidida). Cada paso queda en `recomendacion_auditoria` (`crear` por el sistema y la decisión).
- Aprobar NO escribe inventario ni precios: solo registra la decisión. Ejecutar sería una acción determinista aparte. Hay una prueba que verifica que los conteos de `movimiento_inventario` y `precio_insumo` no cambian.

## Endpoints (también bajo `/api`)
`POST /ia/recomendar {motivo, insumo_id?, idioma?}` → 201 un objeto · `GET /recomendaciones?estado=` · `GET /recomendaciones/{id}` · `POST /recomendaciones/{id}/decision`.
Forma: `{id, tipo, estado, insumo{id,nombre,unidad}, stock, minimo, regla{cantidad,costo,explicacion_corta}, ia{cantidad,costo,pronostico[{fecha,cantidad}],vida_util_dias,...}, precios[{producto_id,nombre,opcion,precio,costo,margen,etiqueta}], explicacion, explicacion_estructurada, explicacion_fuente, aviso, idioma, origen_datos:"sintetico", decidida_*, cambios, auditoria[{accion,quien,cuando,cambios}]}`. Montos como string decimal. Superset para la UI admin: `insumo_id`, `nombre`, `compra` (mismo objeto que `GET /ia/compra-sugerida`), `resultado{cantidad,costo}` (aprobada: la IA; editada: cantidad editada por costo unitario; si no, null). `precios[].etiqueta` es `actual|intermedio|recupera_margen` y `etiqueta_texto` el texto legible.

## Pendiente
- Una recomendación nueva no reemplaza a una abierta anterior del mismo insumo (hay duplicados si se llama dos veces).
- El idioma de la salida del LLM solo se pide en el prompt; no se verifica.
- Aprobar una compra o un precio no ejecuta nada; la ejecución determinista queda para otra feature.
- Sin probar contra Workers AI real (las pruebas usan httpx simulado).

## Cómo explicarlo al jurado
- **¿El LLM decide algo?** No. Los números (cantidades, costos, márgenes, precios) los calcula código con Decimal; el LLM solo redacta y ordena opciones que ya existen. La decisión es de la persona.
- **¿Cómo evitan alucinaciones?** Guardia numérica: cada cifra del texto debe existir en los cálculos; si no, se descarta y se muestra la plantilla con aviso. Además el JSON se valida con un esquema.
- **¿Qué pasa sin internet o si el LLM cae?** Cadena Workers AI → Ollama local (Qwen) → plantilla. La pantalla siempre tiene explicación.
- **¿Quién aprueba?** El administrador aprueba, edita o rechaza; queda auditado (quién, cuándo, qué cambió). Aprobar no mueve inventario ni precios.
- **¿Se compara con lo tradicional?** Cada recomendación trae lado a lado la regla min-max y la propuesta de IA con su costo.
- **¿Los datos son reales?** El pronóstico usa historia sintética y se etiqueta `origen_datos: "sintetico"`.
- **¿Se ven los prompts?** Sí, versionados en `apps/api/src/cba/ia/prompts/`.
