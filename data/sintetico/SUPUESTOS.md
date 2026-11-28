# Supuestos de la historia sintética (F07)

Valores implementados en `apps/api/src/cba/ia/domain/supuestos.py`. Precisiones al implementar: la demanda del día es `base x patrón semanal` (el patrón promedia 1,12, así que la media semanal queda por encima de la base); feriado = x1,3 sobre el día; binomial negativa con dispersión 8; mermas: cada merma del paquete ocurre con probabilidad 1/6 por día con 50-150 % de la cantidad oficial; el precio de la carne sintético llega solo a 48 Bs/kg (el alza a 56 es el evento en vivo del escenario, no historia).

Todo lo de esta carpeta es SINTÉTICO y se marca `origen='sintetico'`. No describe ventas reales de ningún restaurante.

| Supuesto | Valor inicial | Por qué |
|---|---|---|
| Semanas generadas | 12 | Suficiente para estacionalidad semanal y backtest de 4 semanas |
| Semilla | 20261128 | Reproducible |
| Demanda base diaria (decidido 28/11) | PROD-01 12, PROD-02 3, PROD-03 8, PROD-04 10, PROD-05 6 por día hábil | Coherente con el stock y los mínimos del paquete (2,5 kg de carne, mínimo 1,5 kg) |
| Sensibilidad (silpanchería grande) | PROD-01 40, PROD-02 12, PROD-03 25, PROD-04 30, PROD-05 22 | Solo para el rango de impacto (25-86 Bs/día); no se usa para entrenar |
| Patrón semanal | lun 0.8 · mar 0.85 · mié 0.9 · jue 0.95 · vie 1.15 · sáb 1.6 · dom 1.6 | Fin de semana más fuerte (supuesto declarado) |
| Ruido | Binomial negativa | Ventas de conteo con sobre-dispersión |
| Feriados | Bolivia + 14-sep Cochabamba | Librería `holidays` (BO) + manual |
| Precio carne | Trayectoria 46 → 48 → 56 Bs/kg con tendencia tomada de WFP Cochabamba | Calibrado con datos públicos |
| Mermas | Tasas por insumo derivadas de 07_Mermas | Coherente con el paquete |
| Tiempo de entrega proveedor | 1 día (carne, verduras), 2 días (abarrotes) | Supuesto declarado |
| Vida útil refrigerada | carne 3 días, naranja 7 días, tomate 5 días | Supuesto declarado; validar con el equipo |
