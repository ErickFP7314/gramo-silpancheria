# AGENTS.md — Silpanchería El Valle (Hackathon Cochabamba 2026)

## Qué es
Prototipo que conecta el flujo de una silpanchería: pedido (mesero/caja) → comandas por área (cocina/barra) → descuento automático de inventario al gramo → costos y márgenes en tiempo real → recomendaciones de IA que el administrador aprueba. Reto oficial: `docs/plan/01-reto-rubrica-y-datos.md`.

## Dónde estamos
- Estado de features: `python3 harness/feature.py status`. Bitácora: `PROGRESS.md` y `progress/<worktree>.md`.
- Decisiones tomadas: `docs/DECISIONS.md`. Decisiones abiertas: `docs/plan/11-decisiones-del-equipo.md`.
- La prueba que manda: `evals/escenario_oficial.json` (el caso del jurado). Si no pasa, nada más importa.

## Organización
```
apps/api/      FastAPI, monolito modular: src/cba/<modulo>/{domain,application,infra,http}
apps/web/      React + Vite (PWA): /mesero /cocina /barra /admin
data/oficial/  CSV del paquete oficial (no editar)   data/sintetico/  historia generada (etiquetada)
data/externa/  datasets públicos (WFP)               data/private/    nunca al repo
evals/         escenario oficial, backtests, resultados
harness/       feature.py (estado), check_arch.py (reglas), state/
infra/         docker compose (postgres, mosquitto, ollama opcional), Caddy
iot/           contrato MQTT y simulador
docs/          plan/ (investigación), agents/ (guías bajo demanda), pitch/
```

## Comandos (existen cuando F00 está en passing)
- `make up` (Postgres y Mosquitto) · `make dev` (API :8000 y web :5173) · `make seed` · `make check` (lint + tipos + pruebas + reglas)
- `make demo-reset` · `make demo-run` · `make eval`
- `cd apps/api && uv run pytest tests/<archivo> -q` · `cd apps/web && npx playwright test e2e/<archivo>`
- `python3 harness/feature.py next|start|verify|block|status`

## Reglas duras (cada una tiene su porqué)
1. **Dinero y cantidades en `Decimal`, redondeo HALF_UP solo al presentar.** `round(9.545, 2)` da 9.54 y el jurado espera 9.55.
2. **El stock solo cambia con movimientos de kardex del módulo `inventario`, dentro de una transacción.** Así el saldo siempre cuadra con la historia y tres pedidos simultáneos dan el mismo resultado que en serie.
3. **La IA propone, una persona aprueba, el código determinista ejecuta.** El LLM no calcula números ni escribe en inventario o precios. Lo exige la rúbrica (supervisión humana) y evita alucinaciones caras.
4. **Lo sintético se etiqueta (`origen='sintetico'`) y nunca se presenta como real.** Lo exige el reglamento.
5. **Unidades base: g, ml, unid.** Convertir en el borde (Bs/kg → Bs/g); nunca mezclar unidades en el dominio.
6. **Un módulo no toca tablas ni internos de otro**: usa su API pública (`cba.<modulo>`) o un evento.
7. **Commits pequeños y frecuentes, sin reescribir historia** (nada de `push --force`, `rebase` de ramas compartidas ni `amend` tras push). El reglamento sanciona manipular commits y exige historia continua.
8. **Nada de secretos ni datos personales en el repo.** Claves en `.env` (ignorado). Sin CSV fuera de `data/` y `evals/`.
9. **Una feature se declara terminada solo con `harness/feature.py verify`**, nunca a mano.
10. **Las pantallas siguen el diseño B «Peltre» de `DESIGN.md` con la paleta del logo (revisión 28/11), en claro y oscuro, y en ES/EN.** Ningún color fuera de los tokens; ningún texto escrito directo en un componente (todo en los archivos i18n). Lo eligió el equipo y el bono de inglés depende de esto.

## Sesión
- **Al entrar:** lee este archivo, `PROGRESS.md`, tu `progress/<worktree>.md` y `feature.py status`. Toma UNA feature (`next` + `start`). Lee solo las guías que pide esa feature.
- **Al salir:** `make check` en verde, commit, actualiza `progress/<worktree>.md` (hecho, pendiente, siguiente paso exacto). Si pasaste ~60 % de contexto, cierra así y abre sesión nueva.
- Si algo te bloquea más de 15 minutos: `feature.py block FNN "motivo"` y avisa a la persona.

## Guías bajo demanda (lee solo la que necesitas)
| Si vas a... | Lee |
|---|---|
| Arrancar el repo (F00) | `docs/agents/inicializacion.md` |
| Coordinar el trabajo de 2 personas, worktrees, horarios, commits | `docs/agents/flujo-de-trabajo.md` |
| Tocar módulos, capas o dependencias | `docs/agents/arquitectura.md` |
| Inventario, costeo, recetas, alertas, kardex, impuestos | `docs/agents/dominio-y-contabilidad.md` |
| Tablas, migraciones, transacciones | `docs/agents/base-de-datos.md` |
| Endpoints, SSE, contratos con el frontend | `docs/agents/api-y-contratos.md` |
| Pronóstico, compras, LLM, evaluación | `docs/agents/ia.md` |
| Balanzas, sensores, MQTT | `docs/agents/iot.md` |
| Datos, privacidad, uso responsable, secretos | `docs/agents/seguridad-y-datos.md` |
| Escribir pruebas o cerrar una feature | `docs/agents/testing-y-dod.md` |
| Revisar el trabajo de otro agente | `docs/agents/verificador.md` |
| Construir o tocar pantallas (frontend, tema oscuro, inglés) | `docs/agents/frontend-y-diseno.md` y `DESIGN.md` |
