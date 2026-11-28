# Pruebas y Definition of Done

## Tres capas
1. **Estática:** ruff, tsc, eslint, `harness/check_arch.py` (dentro de `make check`).
2. **Comportamiento:** pytest por módulo. Dominio sin base de datos. Casos de uso con Postgres real (contenedor de `make up`, base `cba_test`).
3. **Sistema:** `tests/test_escenario_oficial.py` (lee `evals/escenario_oficial.json`, corre los 3 pedidos en hilos paralelos) y Playwright para los flujos de pantalla.

## Pruebas que no pueden faltar
- Escenario oficial completo: stock final de los 13 insumos, 2 alertas exactas, costos y márgenes antes/después, enrutamiento, 8 envases.
- Redondeo: 9.545 → 9.55 y 10.425 → 10.43.
- Propiedad (hypothesis): para pedidos aleatorios, `saldo == saldo_inicial + suma(movimientos)` y cancelar todo devuelve al saldo inicial.
- Concurrencia: N pedidos en paralelo = mismo saldo que en serie.
- Idempotencia: el mismo `Idempotency-Key` dos veces = un solo pedido.
- IA: guardia numérica rechaza números inventados; JSON inválido → fallback; nunca hay recomendación "aplicada" sin decisión humana.

## Definition of Done (por feature)
- [ ] `python3 harness/feature.py verify FNN` sale 0 (lo marca `passing` con evidencia)
- [ ] `make check` en verde y escenario oficial en verde
- [ ] Sin violaciones de `check_arch.py`
- [ ] Lo visible al jurado funciona en móvil y en el proyector
- [ ] Revisado por el subagente `verificador` (nota A o B)
- [ ] La persona responsable puede explicarlo en 30 segundos
- [ ] Commit(s) pequeños con mensaje claro; `progress/<wt>.md` actualizado
