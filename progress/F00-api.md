# F00 (mitad API): esqueleto de apps/api

## Qué se construyó
- `apps/api` con uv (Python 3.12), FastAPI, SQLAlchemy 2, Alembic, psycopg, pydantic-settings, structlog, sse-starlette. Dev: pytest, pytest-asyncio, hypothesis, ruff.
- `GET /health`: hace `SELECT 1`; responde `{"status":"ok","db":"ok"}` o 503 con el error de la base.
- `shared/config.py`: `DATABASE_URL` desde el entorno; el valor por defecto usa las credenciales de `infra/docker-compose.yml`. El código nunca lee `.env`.
- `shared/dinero.py`: `q2`, `q4` (HALF_UP), `bs_kg_a_bs_g`; rechaza `float`. Prueba de la trampa 9.545 -> 9.55 y 10.425 -> 10.43.
- Módulos vacíos: catalogo compras inventario pedidos comandas costeo alertas ia contabilidad auditoria shared (sin `iot`, salió del MVP).
- Alembic en `apps/api/migrations`, URL tomada de la configuración; migración `f00` vacía.
- `cba.cli` con `seed sintetico eval demo-reset demo-run` (imprimen "pendiente FNN").
- Makefile: `make check` corre arch + ruff + pytest, y lint/typecheck del web solo si existe `apps/web/package.json`. Nuevo: `make migrate`, `API_PORT`.

## Cómo correrlo
```bash
make up && make migrate && make dev
curl -fsS localhost:8000/health
make check
```
Puertos ocupados: `CBA_DB_PORT=5434 make up`, `export DATABASE_URL=postgresql+psycopg://cba:cba_local@127.0.0.1:5434/cba`, `make dev API_PORT=8001`. Los tests de salud usan Postgres real.

## Pendiente
- La parte web de F00 (otro agente), y luego `python3 harness/feature.py verify F00`.
- Pruebas contra `cba_test` cuando haya tablas (F01).

## Cómo explicarlo al jurado
- Monolito modular: un proceso FastAPI, una base PostgreSQL, un directorio por módulo de negocio; `check_arch.py` impide que un módulo toque internos de otro.
- El dinero siempre es `Decimal` con redondeo comercial HALF_UP; `round()` de Python daría 9.54 donde corresponde 9.55, y hay prueba que lo demuestra.
- `/health` consulta la base de verdad (`SELECT 1`) y devuelve 503 si cae, así sabemos si la demo está sana antes de mostrarla.
- Las migraciones con Alembic hacen reproducible el esquema en cualquier máquina; la configuración sale del entorno, sin secretos en el repo.
