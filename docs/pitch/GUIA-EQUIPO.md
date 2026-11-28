# Guía del equipo: demo, estudio y respuestas (28/11)

## 1. Cómo correr la demo (en la laptop o en cualquier computadora con el repo)

```
make up                                   # Postgres
cd apps/api && uv run alembic upgrade head && cd ../..
make demo-reset                           # base en la apertura oficial (2 500 g de carne, etc.)
# API visible en la red (los celulares la usan):
cd apps/api && uv run uvicorn cba.main:app --host 0.0.0.0 --port 8001
# Web compilada apuntando a esa API (otra terminal):
cd apps/web && VITE_API_URL=http://<IP>:8001 npm run build && npx vite preview --host 0.0.0.0 --port 4199
```

- Celulares en el mismo hotspot/red: `http://<IP>:4199/mesero` («Agregar a pantalla de inicio»).
- Cocina y barra: `http://<IP>:4199/cocina` y `/barra` (tablet o pestañas). Admin proyectado: `/admin`.
- Variables de la API: `CORS_ORIGINS=http://<IP>:4199`, `LLM_PROVIDER=workers_ai` (con `CF_ACCOUNT_ID` y `CF_API_TOKEN`), o `plantilla` si no hay internet.
- Ensayo automático del escenario completo: `make demo-run API_URL=http://<IP>:8001` (imprime totales, stock, alertas y comandas; debe terminar en «OK»).
- Antes de cada ensayo: `make demo-reset`.
- Con Docker (perfil app, Caddy en el puerto 80): ver la sección «Despliegue en la laptop de la demo» del README.
- APK: `apps/web/dist-apk/` o `apps/web/android/app/build/outputs/apk/debug/`. Al abrirla, en «Servidor» escribir `http://<IP>:8001` y tocar «Probar conexión».

## 2. Guion en vivo (3 min) — quién hace qué
| Tiempo | Persona | Acción en pantalla |
|---|---|---|
| 0:00-0:15 | P1 | Problema: la carne en Cochabamba 28,9 → 57,2 Bs/kg (WFP) |
| 0:15-0:35 | P2 | `/admin` → Costos → Registrar precio: PROV-01, carne, 56 Bs/kg → márgenes 59,3 → 55,3 / 56,0 → 51,4 / 56,6 → 52,6 |
| 0:35-1:15 | P3 | Dos celulares en `/mesero`: #101 Mesa 3 (6 Clásicos + 4 jugos = 208), #102 Para llevar (4 Clásicos + 4 Trancapechos + 2 sodas = 216, 8 envases), #103 Mesa 1 (2 Trancapechos + 2 jugos + 2 sodas = 80). Cocina recibe solo platos, barra solo bebidas |
| 1:15-1:35 | P2 | `/admin` Resumen: carne 440 g y naranja 500 g bajo mínimo (2 alertas, ni una más); Inventario → kardex de la carne gramo a gramo |
| 1:35-2:25 | P1 | Compras e IA: regla tradicional vs propuesta de Gramo con su explicación; Aprobar. Evaluación: cifras de `evals/resultados.md` |
| 2:25-2:45 | P3 | Botón EN y tema oscuro; (si es la laptop) quitar internet: sigue funcionando |
| 2:45-3:00 | P1 | Costo USD 0 por local, quién lo usa, siguiente paso (piloto) |

## 3. Qué estudiar (1 hora, en este orden)
1. `progress/F03-F05-api.md` — la transacción del pedido (descuento con bloqueo ordenado, envases, comandas, alertas) y la pregunta «¿cómo evitan que tres pedidos simultáneos descuadren el inventario?».
2. `progress/F01-F02.md` — Decimal y redondeo (9,545 → 9,55), costo de reposición (DS 24051 art. 9), apertura y PH-04.
3. `progress/F07-F08-F10.md` — historia sintética, regla tradicional, pronóstico, compra, evaluación y sus límites (la IA NO supera al promedio móvil en pronóstico; sí baja los quiebres frente a la regla).
4. `progress/F09-api.md` — la IA propone, la persona aprueba; el LLM solo explica; guardia contra cifras inventadas; GLM → Ollama → plantilla.
5. `progress/F03-F05-web.md`, `progress/F06-F09-web.md`, `progress/F12.md`, `progress/APK.md` si existe.
6. `docs/plan/13-informe-decisiones-pitch-y-jurado.md` secciones 9 y 10 (34 preguntas con respuesta).

## 4. Números que hay que saber de memoria
- Costos 11,40 → 12,52; 15,40 → 17,00; 9,55 → 10,43. Márgenes 59,3 → 55,3; 56,0 → 51,4; 56,6 → 52,6.
- Totales 208 / 216 / 80 Bs; 8 envases; carne 440 g; naranja 500 g; 2 alertas.
- Evaluación (sintética): pronóstico WAPE 1-7 días AutoETS 36,3 % vs promedio móvil 34,5 %; compras: quiebres 92 (regla) → 1 (con pronóstico).
- LLM: GLM-4.7-Flash en Cloudflare Workers AI ~1,1 s y gratis (10 000 neuronas/día); sin internet Qwen3.5 4B en la laptop (~3,7 tokens/s) o plantilla.
- Pruebas: 152 del backend (incluye el escenario oficial completo en paralelo) + Playwright de la web.

## 5. Decisión pendiente (rápida)
- Horizonte de compra de la IA: hoy 3 días (vida útil de la carne) → propone ~10,9 kg vs 2,56 kg de la regla. Si el frigorífico entrega a diario, conviene horizonte 1 día (≈3-5 kg). Es un parámetro.
