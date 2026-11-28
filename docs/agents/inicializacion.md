# Inicialización (F00): sesión dedicada, una sola vez

Objetivo: dejar un repo que arranca con un comando y que cualquier agente entiende. Sin lógica de negocio.

## Pasos
1. `git init`, primer commit con el harness y los docs tal como están (historia continua desde el minuto cero). Crear repo en GitHub **visible para el jurado** e invitar al compañero.
2. **API** (`apps/api`): `uv init --package cba` con Python 3.12+. Dependencias: `fastapi uvicorn[standard] sqlalchemy>=2 alembic psycopg[binary] pydantic-settings structlog sse-starlette`. Dev: `pytest pytest-asyncio hypothesis httpx ruff`.
   - `src/cba/main.py` con `GET /health` (hace `SELECT 1`).
   - `src/cba/shared/dinero.py`: `q2(x) = x.quantize(Decimal("0.01"), ROUND_HALF_UP)`, `q4`, conversión Bs/kg → Bs/g.
   - Módulos vacíos con `__init__.py`: `catalogo compras inventario pedidos comandas costeo alertas ia iot contabilidad auditoria shared`.
   - Alembic configurado; primera migración vacía.
   - `src/cba/cli.py` con subcomandos stub: `seed sintetico eval demo-reset demo-run iot-simular`.
3. **Web** (`apps/web`): `npm create vite@latest web -- --template react-ts`; Tailwind; TanStack Query; React Router con rutas `/mesero /cocina /barra /admin` (placeholders); i18next con `es` y `en`; `vite-plugin-pwa` (solo manifest por ahora); Playwright con proyecto `mobile` (Pixel 7) y `desktop`. Scripts `lint`, `typecheck`, `test:e2e`.
4. `cp .env.example .env`, `make up`, `make dev`, abrir las 4 rutas.
5. `make check` en verde → `python3 harness/feature.py verify F00`.

## Lista de aceptación
- [ ] `make up && make dev` levanta todo en < 2 min en una máquina limpia
- [ ] `/health` = 200 y reporta la base
- [ ] `make check` corre ruff, pytest, eslint, tsc y `check_arch.py`
- [ ] Las 4 rutas cargan en móvil
- [ ] README con instalación en ≤ 5 comandos
- [ ] Primer commit hecho y repo visible

## Si el equipo elige TypeScript en el backend (decisión D01 alternativa)
Cambiar `apps/api` por NestJS+Fastify+Drizzle, usar `decimal.js` (nunca `number` para dinero) y ajustar las `verification` de `features.json` (las corre `feature.py`). El pronóstico queda en un servicio Python aparte (`apps/ml`, FastAPI).
