# Contrato de comandos. Los objetivos marcados (F00) se completan en la inicialización.
COMPOSE = docker compose -f infra/docker-compose.yml
.PHONY: up down dev seed check test arch sintetico eval demo-reset demo-run

up:            ## Postgres + Mosquitto
	$(COMPOSE) up -d db mqtt
down:
	$(COMPOSE) down
dev:           ## (F00) API :8000 y web :5173
	(cd apps/api && uv run uvicorn cba.main:app --reload --port 8000) & (cd apps/web && npm run dev)
seed:          ## (F01) carga data/oficial
	cd apps/api && uv run python -m cba.cli seed
arch:
	python3 harness/check_arch.py
check: arch    ## (F00) lint + tipos + pruebas + reglas
	cd apps/api && uv run ruff check . && uv run pytest -q
	cd apps/web && npm run lint && npm run typecheck
sintetico:     ## (F07) historia sintética con semilla fija
	cd apps/api && uv run python -m cba.cli sintetico
eval:          ## (F10) backtest IA vs regla tradicional -> evals/resultados.md
	cd apps/api && uv run python -m cba.cli eval
demo-reset:    ## (F11) estado inicial oficial
	cd apps/api && uv run python -m cba.cli demo-reset
demo-run:      ## (F11) precio + 3 pedidos simultáneos contra la API
	cd apps/api && uv run python -m cba.cli demo-run
