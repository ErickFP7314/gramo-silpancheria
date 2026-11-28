# 10 · Qué nos diferencia y cómo lo contamos

> Actualización 28/11: el guion por persona, los datos de bolsillo y las 34 preguntas del jurado están en `13-informe-decisiones-pitch-y-jurado.md`.

## Lo que probablemente hagan todos
Un CRUD de pedidos, una pantalla de cocina, un descuento de inventario y un chat de IA que "recomienda". El jurado pidió explícitamente que la IA no sea un chat genérico.

## Nuestros diferenciadores (en orden de impacto en la rúbrica)
1. **Exactitud demostrable al gramo y al centavo.** El escenario del jurado es una prueba automática que corre en cada commit; usamos Decimal con redondeo comercial (con float, el Trancapecho daría 9,54 y no 9,55). Kardex auditable, concurrente y sin descuadres. → A (25) y D (10).
2. **IA medida contra el método tradicional, con los mismos casos.** Pronóstico + compra inteligente + impacto de precio, comparados con la regla min-max en quiebres, merma, capital inmovilizado y error de pronóstico. Números en `evals/resultados.md`. → B (25) y desempate.
3. **Separación clara: la IA propone, el dueño decide.** El LLM solo explica números calculados por código, con guardia contra cifras inventadas y aprobación auditada. → E (10).
4. **Contabilidad boliviana real, no solo "margen bruto".** Distinguimos costo de reposición (DS 24051 art. 9) del costo contable, mostramos el margen después de IVA 13 % e IT 3 % y el costo de comprar sin factura. → C (20) y preguntas.
5. **Funciona en el local, incluso sin internet.** Todo corre en un servidor de 8 GB; LLM local como respaldo. → bono (+5) y F (10).
6. **Diseño propio y completo.** Identidad del plato de peltre del mercado (propuesta B «Peltre»): cada producto se dibuja como un plato y el borde azul es su margen. Con tema oscuro (peltre azul marino) y bilingüe en toda la interfaz. (El IoT quedó fuera del MVP el 28/11: no está en la rúbrica.)
7. **Bilingüe ES/EN.** Bono barato, útil para turismo gastronómico.
8. **Anclado en Cochabamba con datos públicos.** Carne de 28,9 a 57,2 Bs/kg (2024 → 2026, WFP); inflación 2025 de 20,4 %.

## Impacto con supuestos explícitos (rúbrica C, 10 pts)
| Beneficio | Supuesto | Estimación |
|---|---|---|
| Margen protegido ante alzas | Base: 12 clásicos, 3 especiales, 8 trancapechos/día (coherente con el stock del paquete). Sensibilidad: 40/12/25 | 25,28 a 86 Bs/día sin ajuste ≈ 758 a 2 580 Bs/mes que el dueño ve y decide |
| Tiempo administrativo | Costeo e inventario manual: 1-1,5 h/día (a validar con 3 dueños) | ~25-35 h/mes liberadas |
| Quiebres en hora pico | Medido en backtest IA vs min-max | Ver `evals/resultados.md` (no se inventa antes de medir) |
| Merma visible | Hoy se registra en papel o no se registra | Cada merma con motivo; anomalías por insumo y turno |
Validación propuesta post-evento: piloto de 2 semanas en 1 silpanchería, medir antes/después.

## Las 5 diapositivas
1. **Problema en Cochabamba** (dato WFP + inflación + "hojas dispersas").
2. **Solución y arquitectura** (diagrama de 1 línea + 4 perfiles + local-first).
3. **IA vs método tradicional** (tabla de métricas + qué módulos usan IA y por qué).
4. **Uso responsable** (checklist: datos, privacidad, sintético etiquetado, guardias, humano en el bucle).
5. **Viabilidad** (costos por local, modelo, quién lo mantiene, qué sigue).

## Preguntas probables del jurado (y respuesta corta)
- *¿Por qué no descuentan cuando el plato está listo?* Visibilidad en hora pico; el reverso cubre cancelaciones (D06).
- *¿Qué pasa si dos meseros piden a la vez?* Transacción con bloqueo ordenado; la prueba corre los 3 pedidos en paralelo.
- *¿Cómo saben que la IA funciona?* Backtest con métricas contra baselines y la regla tradicional; datos sintéticos declarados.
- *¿Y si el LLM inventa un número?* Guardia numérica y fallback determinista; nada se aplica sin aprobación.
- *¿Por qué el margen no considera el IVA?* Lo mostramos aparte (F14): 55,3 % bruto vs 45,1 % / 39,3 % después de impuestos según compras con o sin factura.
- *¿Costo por restaurante?* ~USD 0,27/mes de LLM; corre en hardware propio.
- *¿Por qué el costo sube si la carne en el almacén se compró a 48?* Margen a reposición para decidir; contable a costo histórico; la diferencia es resultado por tenencia.
