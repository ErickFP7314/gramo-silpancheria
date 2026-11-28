# 09 · Datos externos: qué descargamos, qué conviene y qué no

## Ya descargado (en `data/externa/`)
| Dataset | Qué trae | Uso | Licencia/fuente |
|---|---|---|---|
| **WFP Food Prices – Bolivia** (`wfp/wfp_food_prices_bol.csv`, 24 959 filas, 2008-01 a 2026-10) | Precios mensuales por mercado; "Cochabamba City" tiene 3 636 filas: carne de res (chuleta con hueso), pollo, papa, huevo, pan, arroz, harina, leche, azúcar | Tendencia y volatilidad reales para calibrar la historia sintética de precios y sostener el impacto local | [HDX/WFP](https://data.humdata.org/dataset/wfp-food-prices-for-bolivia-plurinational-state-of) — citar WFP VAM |

Hallazgos rápidos (Cochabamba, precio minorista, ene-2024 → oct-2026):
| Insumo | Ene-2024 | Oct-2026 | Cambio | Volatilidad mensual (desv.) | Meses con cambio > 5 % |
|---|---|---|---|---|---|
| Carne de res (Bs/kg) | 28,9 | 57,2 | **+97,6 %** | 4,3 % | 4 de 33 |
| Pollo entero (Bs/kg) | 12,6 | 17,1 | +35,7 % | 12,4 % | 19 de 33 |
| Pan (Bs/unid) | 0,50 | 0,77 | +54 % | 5,5 % | 3 de 33 |
| Huevo (Bs/unid) | 0,84 | 0,93 | +10,7 % | 4,6 % | 8 de 33 |
| Papa | — | — | serie con unidades dudosas | 10,2 % | 16 de 33 |

Lectura para el pitch: el precio de la carne del paquete (56 Bs/kg) coincide con el dato público de octubre de 2026 (57,2), y se duplicó en menos de 3 años. Con insumos que cambian de precio casi cada mes, recalcular a mano no es viable.

## Recomendados (descargar si hay tiempo o si se necesitan)
| Dataset | Para qué | Cómo |
|---|---|---|
| Feriados de Bolivia | Rasgo de calendario en el pronóstico | Librería Python `holidays` (país BO) + 14 de septiembre (Cochabamba) a mano |
| INE: IPC y precios promedio por ciudad | Contexto inflacionario oficial | ine.gob.bo (Excel); cifras citadas: 2025 cerró en 20,4 %; oct-2026 interanual 7,08 % |
| FAOSTAT Bolivia (IPC de alimentos) | Serie larga de inflación de alimentos | [HDX](https://data.humdata.org/dataset/bol-faostat-food-prices) |
| Defensoría del Pueblo: sondeos mensuales de precios | Comparación por ciudad (Cochabamba) | PDF mensual en defensoria.gob.bo |
| Open-Meteo histórico (Cochabamba) | Clima como covariable de demanda (hipótesis a probar) | API gratuita sin clave |
| World Bank RTFP | Precios modelados por mercado 2007-2026 | microdata.worldbank.org (catálogo 4483) |

## No recomendados para este reto
- Datasets de ventas de restaurantes de otros países (Kaggle: Recruit, Food Demand): sirven para probar código, no para afirmar nada sobre Cochabamba; licencias variables. Si se usan, solo en pruebas internas.
- Cualquier dato personal (reseñas con nombres, perfiles): prohibido por el reglamento sin autorización.

## Qué pedir a los organizadores
1. ¿Habrá más historial de ventas o mermas (CSV) además del paquete?
2. ¿Qué dispositivos IoT habrá, con qué protocolo y formato?
3. ¿El servidor de 8 GB tiene IP pública, puertos abiertos o salida a internet sin restricciones?
4. Hora exacta del congelamiento y si la demo se hace desde nuestras laptops.
