# Declaración de uso de IA (completar durante el evento)

## Herramientas de IA usadas
| Herramienta | Para qué | Quién la usó |
|---|---|---|
| Claude Code (Anthropic) | Investigación previa del dominio, plan, harness de trabajo, generación y revisión de código | Ambos |
| (otras: Copilot, Gemini, Cursor...) | | |
| GLM-4.7-Flash (Cloudflare Workers AI) / Qwen3.5 4B (Ollama) | Dentro del producto: explicación de recomendaciones | — |
| statsforecast (AutoETS) / Chronos-Bolt | Dentro del producto: pronóstico de demanda | — |

## Qué decidimos, diseñamos o implementamos directamente
- Reglas de negocio (descuento al confirmar, stock negativo con alerta, costo de reposición, regla tradicional) — decisiones del equipo (`docs/DECISIONS.md`).
- Revisión línea por línea del código generado antes de cada commit.
- (completar)

## Herramientas preparadas antes del evento
El harness (`harness/feature.py`, `harness/check_arch.py`, `AGENTS.md`, guías en `docs/agents/`) es tooling genérico de gestión del equipo, adaptado al reto al inicio del evento. No contiene lógica del producto. La investigación previa (permitida por el reglamento) está en `docs/plan/`.

## Riesgos identificados y mitigación
| Riesgo | Mitigación |
|---|---|
| El LLM inventa cifras | Solo explica números calculados por código; guardia numérica; fallback determinista |
| Decisiones automáticas equivocadas | Toda recomendación requiere aprobación humana, auditada |
| Datos sintéticos confundidos con reales | Columna `origen` y etiqueta visible |
| Código generado que no entendemos | Revisión humana, subagente verificador, pruebas del escenario oficial |
| Filtración de claves | `.env` ignorado, detector de secretos en `make check` |
