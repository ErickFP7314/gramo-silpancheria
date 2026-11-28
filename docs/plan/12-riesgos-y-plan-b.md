# 12 · Riesgos y plan B

| Riesgo | Probabilidad | Impacto | Mitigación | Plan B |
|---|---|---|---|---|
| Wi-Fi del CBA falla en la demo | Media | Alto | Local-first: API, base y web en la laptop/servidor en LAN | Hotspot de celular; video grabado antes del congelamiento |
| El LLM tarda o falla en vivo | Media | Medio | Pre-generar la explicación al crear la recomendación; timeout 12 s | Mostrar versión determinista con aviso (sigue siendo IA de pronóstico) |
| Escenario oficial da un número distinto | Baja (hay prueba) | Muy alto | `test_escenario_oficial.py` en cada commit | `make demo-reset` y repetir; nunca editar números a mano |
| No alcanza el tiempo para F08-F10 | Media | Alto (25 pts) | Empezar F07 temprano el sábado; versión mínima: SeasonalNaive vs promedio móvil + compra con ROP | Mostrar comparación con lo que haya medido, sin inflar |
| Servidor de casa caído o sin internet | Media | Bajo | La demo en vivo corre en la laptop; el servidor solo publica la URL | Túnel desde la laptop si hay Wi-Fi; video |
| Laptop de 8 GB lenta con Ollama | Media | Medio | Web compilada, cerrar apps, explicación pre-generada | Modelo de 1,5-2B o plantilla, dicho en el pitch |
| Túnel rápido sin SSE | Alta si no hay dominio | Medio | Túnel con nombre | Plan B por consulta cada 2 s ya implementado |
| Se acaba el plan gratuito de Workers AI | Baja | Bajo | Pre-generar explicaciones | Ollama local o plantilla |
| IoT | — | — | Descartado del MVP el 28/11 | — |
| Batería de la laptop de demo al 0 % y «Not charging» (HP i5-8265U, 7,6 GiB, Omarchy) | Alta | Muy alto | Demo siempre enchufada; llevar el cargador y una zapatilla | Segunda laptop con el mismo `docker compose` y el video de respaldo |
| Agente genera código que nadie entiende | Media | Alto (preguntas) | Revisión humana antes de cada commit, verificador, 5 min de "explícame" en cada integración | — |
| Historia de commits pobre | Baja | Medio | Commits cada 20-40 min; recordatorio en cada integración | — |
| Clave de API filtrada en el repo público | Baja | Alto | `.env` ignorado + `check_arch.py` busca secretos | Revocar de inmediato |
| Cansancio | Alta | Alto | Dormir 6 h; congelar features a las 10:30 | Recortar Should/Could sin culpa |
