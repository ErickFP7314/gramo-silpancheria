# Datos externos

- `wfp/wfp_food_prices_bol.csv` y `wfp/wfp_markets_bol.csv`: precios de alimentos de Bolivia (WFP VAM vía Humanitarian Data Exchange), 2008-01 a 2026-10, incluye mercado "Cochabamba City". Descargado el 2026-11-27 de https://data.humdata.org/dataset/wfp-food-prices-for-bolivia-plurinational-state-of . Uso: tendencia y volatilidad de precios de carne, papa, huevo, pan y pollo para calibrar la historia sintética y sostener el impacto local. Citar la fuente en el pitch.
- Atención: algunas series tienen unidades dudosas (papa "KG" con valores de ~60-90 Bs). Revisar antes de usar.
