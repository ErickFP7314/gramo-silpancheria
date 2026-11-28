# 01 · Reto, rúbrica y datos oficiales

## El reto en una línea
Prototipo funcional que conecte el flujo de la "Silpanchería El Valle": pedido → comandas por área → descuento automático de inventario (g, ml, unid) → costos y márgenes en tiempo real, con IA de utilidad demostrable para decidir. **Descontar inventario y recalcular costos son reglas deterministas** (requisito clave de evaluación).

## Calendario que manda (reglamento)
- Vie 27/11 19:00-20:15 anuncio · **20:15 inicio** (remoto).
- Sáb 28/11 08:00-12:00 trabajo presencial en el CBA (25 de Mayo casi Plaza Colón) · congelamiento 30 min antes de los pitches · 12:30-14:30 pitches (3 min demo + 2 min preguntas).
- Tiempo útil real: ~4 h el viernes + ~1 h temprano el sábado + 4 h presenciales ≈ **9 h** de desarrollo, no 12.

## Reglas que cambian decisiones técnicas
| Regla | Consecuencia |
|---|---|
| Desarrollo relevante solo durante el evento; no llegar con código funcional para este reto | Todo el código del producto se escribe desde el 27/11 20:15. El harness (scripts de gestión) se declara como herramienta del equipo |
| Repo visible, historia de commits continua, sin commit masivo final, sin manipular commits | Commits cada 20-40 min; nada de force-push ni squash (regla dura 7) |
| README con problema, solución, usuario, tecnologías, instalación, ejecución, cómo correr la demo | Plantilla lista en `README.md` |
| Declaración de uso de IA; datos, prompts y configuraciones en el repo | `docs/declaracion-uso-ia.md`, prompts versionados en `apps/api/src/cba/ia/prompts/` |
| Datos sintéticos claramente identificados; no inventar precios como verificados | Columna `origen` y etiqueta visible |
| Plan de respaldo si hay internet inestable (video, capturas, datos locales) | Local-first + video grabado antes del congelamiento |

## Rúbrica (100 + 5) y dónde ganamos cada punto
| Criterio | Pts | Qué haremos |
|---|---|---|
| A. Demo en vivo flujo completo | 15 | Escenario oficial ejecutado en vivo en 4 pantallas (F03-F06, F11) |
| A. Arquitectura y repo | 10 | Monolito modular, reglas ejecutables, pruebas del escenario, commits limpios |
| B. Comparación con alternativa sin IA | 8 | Regla tradicional vs IA con los mismos casos, tabla en vivo (F07, F09) |
| B. Implementación técnica de IA | 12 | Pronóstico + compras + impacto de precio + LLM con herramientas y guardias (F08, F09) |
| B. Evaluación y evidencia | 5 | `evals/resultados.md`: WAPE/MASE, quiebres, merma, capital (F10) |
| C. Comprensión + alineación con la sede | 10 | Cochabamba, silpancho, inflación 2025 de 20,4 %, carne x2 desde 2024 (WFP) |
| C. Impacto con supuestos explícitos | 10 | Bs/día perdidos por alza sin repricing, horas ahorradas, quiebres evitados, todos con supuestos |
| D. Pitch + preguntas | 10 | Guion de 3 min ensayado; ambos explican todo |
| E. Uso responsable | 10 | Checklist cumplido (ver `docs/agents/seguridad-y-datos.md`) |
| F. Escalabilidad/costos + adopción | 10 | Costos por restaurante, modelo SaaS, quién lo usa y mantiene |
| Bono | +5 | Uno basta: inglés (barato), offline/Edge con LLM local, o técnica avanzada con mejora medida |

Desempate: gana más puntaje en IA → luego prototipo → luego impacto. La IA es el criterio que más pesa en un empate.

## Datos oficiales (transcritos en `data/oficial/`)
5 productos (3 platos a Cocina, 2 bebidas a Barra), 13 insumos, recetas con gramaje, 8 proveedores, 10 registros de precios, saldo inicial y mínimos, 12 líneas de pedidos (4 históricas + 3 del caso), 6 mermas.

### Verificación del caso oficial (Decimal, HALF_UP)
| Producto | Costo antes | Costo después | Margen antes | Margen después |
|---|---|---|---|---|
| PROD-01 Silpancho Clásico (28) | 11.40 | 12.52 (+1.12) | 59.3 % | 55.3 % |
| PROD-02 Silpancho Especial (35) | 15.40 | 17.00 (+1.60) | 56.0 % | 51.4 % |
| PROD-03 Trancapecho (22) | 9.55 (exacto 9.545) | 10.43 (exacto 10.425) | 56.6 % | 52.6 % |
| PROD-04 Jugo (10) | 3.60 | 3.60 | 64.0 % | 64.0 % |
| PROD-05 Soda (8) | 4.50 | 4.50 | 43.8 % | 43.8 % |

Stock final tras los 3 pedidos: carne 440 g (mín. 1 500), naranja 500 g (mín. 2 000) → **2 alertas, ni una más**; soda 44, envases 92 (8 descontados), arroz 3 440, papa 3 720, huevo 44, pan molido 1 550, pan 24, tomate 1 820, cebolla 1 580, locoto 470, aceite 3 500. Totales: PED-101 208 Bs, PED-102 216 Bs, PED-103 80 Bs. Todo está codificado en `evals/escenario_oficial.json`.

### Inconsistencias y trampas del paquete (y cómo las resolvemos)
1. **"12 insumos" vs 13 listados.** Usamos los 13 (INS-13 envase es necesario para el caso).
2. **Redondeo.** `round(9.545, 2)` en Python da 9.54; el jurado publica 9.55. Decimal + HALF_UP obligatorio.
3. **Saldo inicial vs historia.** Si se restan los pedidos históricos y las mermas (p. ej. MER-06, 180 g de carne el 27/11), la carne no terminaría en 440 g. Conclusión: el saldo inicial es la apertura posterior a esa historia.
4. **PH-04 (56 Bs/kg) aparece fechado el 27/11** pero el caso lo ejecuta en vivo. Se importa sin vigencia y se registra durante la demo.
5. **Envase "por cada plato".** Las sodas para llevar no consumen envase (4 + 4 platos = 8).
6. **Estados del historial** incluyen "Entregado", que no está en el flujo de Cocina/Barra: lo usa el mesero al servir.
7. **Food cost alto:** el Silpancho Clásico pasa de 40,7 % a 44,7 % de costo de insumos sobre precio; referencias de la industria hablan de 28-32 % en restaurantes casuales (Toast), lo que refuerza la necesidad de vigilar márgenes.
8. **Historia de ventas mínima** (4 pedidos): no alcanza para entrenar nada. Por eso la historia sintética etiquetada (F07) y la petición de más datos a los organizadores.
