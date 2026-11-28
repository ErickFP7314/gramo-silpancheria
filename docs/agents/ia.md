# IA: qué hace, qué no, cómo se evalúa

Detalle, alternativas y fuentes: `docs/plan/06-ia-y-ml.md`.

## Opciones del reto que cubrimos
- **Núcleo (Must):** 1 Compras inteligentes + 4 Impacto y precios, alimentadas por 2 Predicción de demanda.
- **Should:** 3 Detección de anomalías (consumo teórico vs real con IoT o conteo).

## Tubería de una recomendación
1. Disparador: cambio de precio, alerta de stock o pedido manual del admin.
2. Herramientas deterministas (código, no LLM): `pronostico(producto, horizonte)` → `necesidades_insumo` (explosión de recetas) → `compra_sugerida` (stock de seguridad, entrega, vida útil, tendencia de precio) → `impacto_precio` (costo, margen, precio para recuperar margen objetivo, escenarios).
3. Regla tradicional en paralelo con los mismos datos (min-max 2× mínimo; precio sin cambio hasta revisión mensual).
4. LLM recibe SOLO los resultados de las herramientas y devuelve JSON validado con Pydantic: `{resumen, opciones:[{titulo, accion, justificacion, riesgo}], recomendada, advertencias}` en el idioma pedido.
5. Guardia numérica: todo número del texto del LLM debe existir en la salida determinista (tolerancia 0.01). Si no, se descarta el texto y se muestra la versión determinista con aviso "explicación no disponible".
6. Se guarda como `recomendacion` estado `propuesta`. El admin aprueba, edita o rechaza. Nada se ejecuta solo.

## Proveedores de LLM (puerto `LlmClient`)
- `WorkersAiLlm` (`@cf/zai-org/glm-4.7-flash` vía REST de Cloudflare Workers AI; `CF_ACCOUNT_ID` y `CF_API_TOKEN` en `.env`): demo en línea, plan gratuito. **Enviar siempre `"chat_template_kwargs": {"enable_thinking": false}`**: sin eso GLM-4.7-Flash gasta los `max_tokens` razonando y devuelve `content: null`. Medido el 28/11: 1,1 s y 1,8 neuronas por explicación corta (unas 5 600 por día en el plan gratuito). La respuesta viene en `result.choices[0].message.content` (formato OpenAI).
- `AnthropicLlm` (`claude-haiku-5-5`): alternativa opcional si GLM responde mal en español.
- `OllamaLlm` (`qwen3.5:4b` en la laptop de la demo): modo sin internet (bono Edge). Verificar tamaño del tag antes de bajarlo.
- `FakeLlm`: pruebas deterministas. Las pruebas NUNCA llaman a un LLM real.
- Timeout 12 s; presupuesto diario en `.env`; prompts versionados en `apps/api/src/cba/ia/prompts/` (se entregan en el repo, lo pide el reglamento).

## Pronóstico
- `statsforecast`: AutoETS y SeasonalNaive con temporada 7; promedio móvil 4 semanas mismo día como "método tradicional".
- Opcional: Chronos-Bolt (tiny/small) en CPU como modelo fundacional sin entrenamiento; solo si mejora WAPE en el backtest.
- Con historia sintética: se declara. Con datos reales que entreguen los organizadores: reentrenar y repetir `make eval`.

## Evaluación (`make eval` → `evals/resultados.md`)
- Pronóstico: WAPE y MASE en las últimas 4 semanas (origen móvil) vs SeasonalNaive y promedio móvil.
- Políticas de compra (simulación día a día con la misma demanda): quiebres (insumo-día con faltante), platos no servidos, merma por vencimiento (g y Bs), capital promedio inmovilizado, costo de compras.
- Escenario oficial: la recomendación existe, es revisable y difiere de la regla tradicional de forma explicada.
- Casos de prueba de la guardia numérica y del JSON (respuestas inválidas, números inventados, idioma).
