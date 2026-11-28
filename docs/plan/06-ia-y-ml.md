# 06 · IA y Machine Learning: qué usar, dónde corre, cómo se mide

Reglas para agentes: `docs/agents/ia.md`.

## Qué módulos usan IA y cuáles no (lo exige la rúbrica B)
| Módulo | ¿IA? | Razón |
|---|---|---|
| Descuento de inventario, costeo, alertas de mínimo | **No** | El reto exige reglas deterministas; un error de IA aquí es dinero perdido |
| Pronóstico de demanda | Sí (estadístico/ML) | Hay incertidumbre real; se mide contra baselines |
| Compra sugerida | Híbrido | Fórmulas de inventario + pronóstico + restricciones; el ML aporta la demanda |
| Impacto de precio | Determinista + escenarios | La elasticidad no se conoce: no se inventa |
| Explicación y priorización de opciones | LLM | Lenguaje claro para un dueño no técnico, en ES/EN |
| Detección de anomalías | Estadístico (MAD/z robusto); Isolation Forest con más datos | Pocos datos: métodos robustos e interpretables |

## Opciones de modelo de pronóstico (con 8 GB y CPU)
| Opción | Tipo | Pros | Contras | Uso |
|---|---|---|---|---|
| Promedio móvil 4 semanas, mismo día | Baseline "del dueño" | Lo que se hace a mano | Ignora tendencia | Método tradicional |
| SeasonalNaive (s=7) | Baseline estadístico | Fuerte con estacionalidad semanal | Ruido | Referencia MASE |
| **AutoETS / AutoARIMA (statsforecast)** | Estadístico | Segundos en CPU, intervalos, explicable | Una serie a la vez | **Recomendado** |
| LightGBM con rasgos (día, feriado, precio) | ML | Mezcla variables | Necesita más historia | Si llegan datos reales |
| **Chronos-Bolt** tiny/mini/small (9M/21M/48M parámetros) | Modelo fundacional, cero entrenamiento | Funciona con poca historia; corre en CPU | PyTorch pesa ~1 GB | Opcional "técnica avanzada" si mejora WAPE |
| TimesFM 2.5 (200M) | Fundacional | Fuerte en benchmarks | Más lento en CPU | No para la demo |
| TimeGPT (Nixtla) | API paga | Cero mantenimiento | Costo y datos salen del local | Alternativa comercial |

Tamaños y comparativas: [arXiv 2602.10848](https://arxiv.org/abs/2602.10848) (TTM 0,86M parámetros en CPU; Chronos-Bolt; TimesFM-2.5 200M). En varias evaluaciones de 2026, Chronos-2 y TimesFM 2.5 son competitivos sin reentrenar ([arXiv 2512.07624](https://arxiv.org/pdf/2512.07624)).

**¿Entrenar un modelo de deep learning?** No con 4 pedidos de historia ni en 9 horas. Fine-tuning de un LLM tampoco: el valor está en la tubería y la medición. La "técnica avanzada con mejora medida" más honesta es un modelo fundacional de series de tiempo cero-shot o un RAG sobre las reglas del negocio, comparado contra baselines en el mismo backtest.

## LLM: en la nube y local
| Opción | Dónde | Costo | Para qué |
|---|---|---|---|
| **GLM-4.7-Flash** (`@cf/zai-org/glm-4.7-flash`, Cloudflare Workers AI) — **elegido 28/11** | API REST | Gratis hasta 10 000 neuronas/día; luego USD 0,011 por 1 000 neuronas | Demo en línea; multilingüe, 131K de contexto, llamadas a herramientas. No cabe en 8 GB (~30B MoE): solo en la nube |
| Claude Haiku 5.5 (`claude-haiku-5-5`) — opcional | API | ~USD 0,10 / 0,50 por millón de tokens de entrada/salida (prompts ≤ 100K) | Demo en línea: rápido y en buen español |
| **Qwen3.5 4B** vía Ollama | Servidor 8 GB, CPU | 0 | Modo sin internet (bono Edge). Verificar tamaño del tag (guías reportan 3,3 GB y otras 6,6-7,6 GB según cuantización) |
| Ministral 3 3B / Phi-4-mini / Gemma 3 4B | Local | 0 | Alternativas si Qwen no entra o responde mal en español |
| FakeLlm | Pruebas | 0 | Determinismo en CI |

Fuentes sobre modelos para 8 GB: [openclawdc](https://openclawdc.com/blog/best-local-llms-8gb-ram/), [PromptQuorum](https://www.promptquorum.com/local-llms/small-local-llm-models), [dev.to](https://dev.to/joseph_orduna_b458c7df808/which-local-llm-fits-your-ram-best-ollama-models-for-4gb-8gb-16gb-and-32gb-in-2026-2dmf). En CPU un 4B genera pocas palabras por segundo: para la demo, pre-generar la explicación al disparar la recomendación (no al abrir la pantalla).

Con GLM-4.7-Flash en Workers AI el costo de la demo y del piloto es USD 0 dentro del plan gratuito. Referencia con Haiku 5.5: ~2 500 tokens de entrada + 400 de salida ≈ USD 0,00045. 20 al día ≈ USD 0,27 al mes por restaurante.

## Guardias contra alucinaciones
1. El LLM no recibe la base de datos: recibe el JSON de las herramientas.
2. Salida con esquema (Pydantic); si no valida, reintento único y luego fallback determinista.
3. Guardia numérica: cada número del texto debe existir en los datos (±0,01).
4. Prohibido recomendar acciones fuera del catálogo (por ejemplo, cambiar receta) salvo como "opción a evaluar".
5. Idioma forzado (es/en) y tono para un dueño de restaurante.
6. Todo queda en `propuesta` hasta la decisión humana; auditoría con prompt_version y modelo.

## Evaluación (lo que se muestra al jurado)
- Backtest con origen móvil en 4 semanas de historia sintética: WAPE y MASE de AutoETS (y Chronos si se usa) vs SeasonalNaive vs promedio móvil.
- Simulación de políticas con la misma demanda: quiebres de stock, platos no servidos, merma por vencimiento, capital inmovilizado, costo de compras. Regla min-max vs política IA.
- Escenario oficial: la recomendación aparece tras el alza y las alertas, y difiere de la regla de forma explicada.
- Pruebas de la guardia (números inventados → rechazo) y del JSON.
- Honestidad: "mejora medida en datos sintéticos; con datos reales se repite el mismo `make eval`".
