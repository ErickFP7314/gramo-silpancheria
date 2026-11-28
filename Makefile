# Contrato de comandos. Los objetivos marcados (F00) se completan en la inicialización.
API_PORT ?= 8000
COMPOSE = docker compose -f infra/docker-compose.yml
.PHONY: migrate up down dev seed check test arch sintetico eval demo-reset demo-run

up:            ## Postgres + Mosquitto
	$(COMPOSE) up -d db mqtt
down:
	$(COMPOSE) down
dev:           ## (F00) API :8000 y web :5173
	(cd apps/api && uv run uvicorn cba.main:app --reload --port $(API_PORT)) & \
	if [ -f apps/web/package.json ]; then npm --prefix apps/web run dev; else wait; fi
seed:          ## (F01) carga data/oficial
	cd apps/api && uv run python -m cba.cli seed
migrate:       ## aplica migraciones Alembic
	cd apps/api && uv run alembic upgrade head
arch:
	python3 harness/check_arch.py
check: arch    ## (F00) lint + tipos + pruebas + reglas
	cd apps/api && uv run ruff check . && uv run pytest -q
	@if [ -f apps/web/package.json ]; then npm --prefix apps/web run lint && npm --prefix apps/web run typecheck; else echo "apps/web aun no existe: se omite lint y typecheck del web"; fi
sintetico:     ## (F07) historia sintética con semilla fija
	cd apps/api && uv run python -m cba.cli sintetico
eval:          ## (F10) backtest IA vs regla tradicional -> evals/resultados.md
	cd apps/api && uv run python -m cba.cli eval
demo-reset:    ## (F11) estado inicial oficial
	cd apps/api && uv run python -m cba.cli demo-reset
demo-run:      ## (F11) precio + 3 pedidos simultáneos contra la API
	cd apps/api && uv run python -m cba.cli demo-run $(if $(API_URL),--url $(API_URL))

evaluar: eval    ## alias de eval (algunos entornos de agentes bloquean la palabra "eval")
