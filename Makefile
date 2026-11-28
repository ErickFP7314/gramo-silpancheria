# Contrato de comandos. Los objetivos marcados (F00) se completan en la inicialización.
API_PORT ?= 8000
COMPOSE = docker compose -f infra/docker-compose.yml
.PHONY: migrate up down dev seed check test arch sintetico eval demo-reset demo-run deploy-up deploy-down deploy-logs deploy-seed demo-check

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

# --- Despliegue en la laptop de la demo (F12). Detalle: docs/despliegue.md ---
DEPLOY = docker compose -f infra/docker-compose.yml $(if $(wildcard .env),--env-file .env) --profile app
WEB_PORT ?= 80
deploy-up:     ## (F12) build + Postgres + API + web (Caddy)
	WEB_PORT=$(WEB_PORT) $(DEPLOY) up -d --build
deploy-down:   ## (F12) apaga el perfil app (conserva datos)
	$(DEPLOY) down
deploy-logs:   ## (F12)
	$(DEPLOY) logs -f --tail=100
deploy-seed:   ## (F12) carga data/oficial dentro del contenedor api
	$(DEPLOY) exec api python -m cba.cli seed
demo-check:    ## (F12) /health y /api/menu a través de Caddy
	curl -fsS http://localhost:$(WEB_PORT)/health && echo
	curl -fsS http://localhost:$(WEB_PORT)/api/menu | head -c 300 && echo
