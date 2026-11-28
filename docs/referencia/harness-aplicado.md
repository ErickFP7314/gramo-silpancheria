# Qué tomamos de `Hanress.md` y qué no (adaptado al reto Silpanchería El Valle)

Criterio: adoptar lo que reduce el riesgo de **declarar terminado algo que no funciona** o de **perder el estado entre sesiones** en 12 horas con 2 personas; adaptar lo que asume equipos grandes o semanas de trabajo; descartar lo que cuesta más de lo que aporta en una hackathon.

| Idea del documento | Decisión | Dónde quedó |
|---|---|---|
| El repositorio es la única fuente de verdad | **Adoptada** | Todo el plan, reglas y estado están en archivos del repositorio |
| AGENTS.md de 50-100 líneas como mapa; detalles bajo demanda | **Adoptada** (~75 líneas) | `AGENTS.md` + `docs/agents/` con tabla de "cuándo leer qué" |
| `CLAUDE.md` / otros harnesses | **Adaptada**: un solo `AGENTS.md`; `CLAUDE.md` y `GEMINI.md` solo lo importan | Raíz |
| Instrucciones justificadas (por qué, cuándo, cuándo eliminarlas) | **Adaptada**: el "por qué" va en las reglas duras y en `docs/DECISIONS.md`; la caducidad en "Revisar" | `AGENTS.md`, `docs/DECISIONS.md` |
| Un índice/arquitectura por módulo | **Adoptada** | `apps/*/README.md`, `packages/*/README.md`, `infra/README.md` |
| `PROGRESS.md` y `DECISIONS.md` | **Adoptada** | `PROGRESS.md`, `docs/DECISIONS.md` |
| Aislamiento ACID (cada agente su progreso o su rama) | **Adaptada**: `progress/<worktree>.md` por worktree y estado de features en un archivo por feature, para evitar conflictos al integrar | `progress/`, `harness/state/` |
| Sesión de inicialización separada | **Adoptada** | F00 y `docs/agents/inicializacion.md` |
| Rituales de entrada y salida de sesión | **Adoptada** (resumida) | `AGENTS.md`, sección "Sesión" |
| Traspaso al pasar ~60 % del contexto | **Adoptada** | `AGENTS.md` |
| WIP=1 | **Adoptada**, controlada por herramienta (por worktree) | `harness/feature.py start` |
| Lista de features con (comportamiento, verificación, estado) | **Adoptada** + exclusiones; el caso del jurado es la prueba maestra (`evals/escenario_oficial.json`) | `features.json` |
| El agente no cambia el estado; lo hace el harness tras verificar | **Adoptada** | `harness/feature.py verify` |
| Verificación en 3 capas (estática, comportamiento, sistema/e2e) | **Adoptada** | `docs/agents/testing-y-dod.md` |
| Reglas de arquitectura ejecutables con mensajes QUÉ/POR QUÉ/CÓMO | **Adoptada** | `harness/check_arch.py` |
| Convertir errores repetidos en reglas | **Adoptada** | `docs/agents/flujo-de-trabajo.md` |
| Separar generador y verificador; rúbrica de evaluación | **Adoptada** | `.claude/agents/verificador.md`, `docs/agents/verificador.md` |
| Worktrees para agentes en paralelo; "tu atención es el límite" | **Adoptada**: máximo 2 agentes por persona | `docs/agents/flujo-de-trabajo.md` |
| Estado limpio al cerrar sesión | **Adoptada** | `AGENTS.md`, sección "Sesión" |
| Fusionar rápido cuando revisar cuesta más que corregir | **Adaptada**: ventanas de integración (vie 23:00, sáb 09:30 y 10:30) en vez de revisiones por PR | `docs/agents/flujo-de-trabajo.md` |
| Empezar desde plantillas | **Adoptada** | `docs/agents/inicializacion.md` |
| Documento de calidad por módulo (semanal) | **Descartada** para la hackathon; retomar al lanzar | — |
| Simplificar el harness cada mes | **Adaptada**: revisión única después de la hackathon | `docs/agents/flujo-de-trabajo.md` |
| Trazas OpenTelemetry de sesiones de agentes | **Descartada**: costo alto para 12 horas | — |
| `/goal`, `/loop`, automatizaciones programadas, rutinas en la nube | **Descartadas** en la hackathon: el riesgo de "deuda de verificación" y de gasto de tokens supera el beneficio en un día. Se pueden usar después (por ejemplo, `/loop` para vigilar CI) | — |
| Ingeniería de grafos multiagente | **Descartada**: no cumplimos los criterios (ramificaciones y retrocesos reales) | — |
| Pi Agent / construir un harness propio | **Descartada**: usamos los harnesses que ya tienen (Claude Code u otros) | — |
