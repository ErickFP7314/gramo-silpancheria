# Flujo de trabajo: 2 personas, cada una con agentes

## Calendario real (reglamento)
| Cuándo | Dónde | Qué |
|---|---|---|
| Vie 20:15 → ~01:00 | Remoto | Decisiones (20 min) → F00 → F01/F02/F03/F04 → escenario oficial en verde |
| Vie 01:00 → 07:00 | — | Dormir. Un equipo cansado pierde la ronda de preguntas (10 pts) |
| Sáb 07:00 → 08:00 | Remoto | F07 + F08 (A) · F05 + F06 (B) |
| Sáb 08:00 → 10:30 | CBA (acreditación) | F09, F10, F11, F13 · integración 09:30 |
| Sáb 10:30 → 11:30 | CBA | F12 despliegue, grabar video de respaldo, 5 diapositivas, declaración de IA, ensayo x3 |
| Sáb ~12:00 | CBA | **Congelamiento de código** (30 min antes de los pitches de 12:30). Después no se toca nada |

Ventanas de integración: **vie 23:00**, **sáb 09:30**, **sáb 10:30**. En cada una: `git pull`, `make check`, escenario oficial, `feature.py status`.

## Roles
- **Persona A (dominio y datos):** base de datos, inventario, costeo, pronóstico, compras, evaluación, IoT, despliegue. Es líder técnico: único que edita `features.json` y `docs/DECISIONS.md`.
- **Persona B (producto y experiencia):** importación, 4 pantallas, SSE, recomendación con LLM, inglés, modo demo, guion y diapositivas.
- Ambas deben poder explicar TODO el sistema: el jurado pregunta a cualquiera. Cada integración termina con 5 minutos de "explícame lo que hiciste".

## Worktrees y agentes
- Cada persona trabaja en su worktree: `git worktree add ../wt-a -b a/F02` (y `wt-b`). Máximo **2 agentes en paralelo por persona**: la atención humana es el cuello de botella.
- WIP = 1 por worktree, controlado por `harness/feature.py start`.
- Generador y verificador separados: al terminar una feature, otra sesión (subagente `verificador`) la revisa con `docs/agents/verificador.md` antes de integrar.

## Commits (el jurado mira el historial)
- Commits pequeños cada 20-40 minutos, en español, formato `tipo(modulo): qué` (`feat(inventario): descuento transaccional con bloqueo ordenado`).
- Integrar a `main` con merge normal (sin squash) para conservar la historia continua.
- **Prohibido:** `push --force`, reescribir historia publicada, commits masivos al final. El reglamento lo sanciona.
- Cada commit con `make check` en verde. Si un agente hizo el código, el humano lo lee antes del commit: hay que poder defenderlo.

## Formatos
- `progress/<worktree>.md`: feature activa · hecho · pendiente · siguiente paso exacto · dudas.
- `PROGRESS.md`: una línea por integración.
- `docs/DECISIONS.md`: Dxx · decisión · por qué · cómo escala · cuándo revisar.

## Cuándo preguntar a un humano (y no decidir el agente)
Cambios en `features.json`, en el contrato de la API, en el esquema de base de datos compartido, en reglas de `check_arch.py`, cualquier cosa que toque el escenario oficial, dependencias nuevas pesadas (>50 MB) y todo lo que se muestre al jurado.

## Mantenimiento del harness
- Un error que un agente comete dos veces se vuelve regla en `check_arch.py` (con QUÉ/POR QUÉ/CÓMO) o línea en `AGENTS.md`.
- Una regla que solo estorba se borra. Revisión única después de la hackathon.
- El harness (este archivo, `feature.py`, `check_arch.py`) es herramienta del equipo, no producto: se declara en la Declaración de uso de IA.
