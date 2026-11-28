# Gramo · Gestión inteligente para la Silpanchería El Valle

> Hackathon Cochabamba 2026. Nombre de trabajo; completar al final del evento.

## Problema
En los restaurantes de Cochabamba el control de pedidos, inventario y costos es manual o en hojas sueltas. Con insumos que cambian de precio casi cada mes (la carne de res pasó de 28,9 a 57,2 Bs/kg entre 2024 y 2026, datos WFP), el dueño no sabe cuánto le cuesta cada plato, se queda sin stock en hora pico y no ve sus mermas.

## Solución
Pedido (mesero/caja) → comandas por área (cocina/barra) en tiempo real → descuento automático de inventario al gramo → costos y márgenes recalculados al instante → recomendaciones de compra y precio con IA, comparadas con la regla tradicional y aprobadas por el administrador.

## Usuarios
Mesero/caja, cocina, barra y administrador de restaurantes de comida tradicional.

## Tecnologías
FastAPI · PostgreSQL 17 · React + Vite (PWA) · SSE · statsforecast · GLM-4.7-Flash (Cloudflare Workers AI) / Ollama (Qwen3.5 4B) · Docker Compose · Caddy · Cloudflare Tunnel · i18n ES/EN · tema claro/oscuro.

## Instalación y ejecución
Requisitos: Docker, `uv` (Python 3.12) y Node 20+.
```bash
make up                         # Postgres (y Mosquitto)
make migrate                    # migraciones Alembic
make dev                        # API :8000 (y web :5173 cuando exista apps/web)
curl -fsS localhost:8000/health # {"status":"ok","db":"ok"}
make check                      # ruff + pytest + reglas de arquitectura (+ lint/tipos del web)
```
La API lee `DATABASE_URL` del entorno (por defecto, el Postgres de `infra/docker-compose.yml`).
Si el puerto 5432 está ocupado: `CBA_DB_PORT=5434 make up` y
`export DATABASE_URL=postgresql+psycopg://cba:cba_local@127.0.0.1:5434/cba`. Para otro puerto de la API: `make dev API_PORT=8001`.

## Despliegue en la laptop de la demo
Requisitos en la laptop: Docker + Compose, Ollama nativo (`ollama pull qwen3.5:4b`) y el `.env` (variables en `docs/despliegue.md`).
```bash
git clone <repo> ~/gramo-silpancheria && cd ~/gramo-silpancheria
sudo systemctl edit ollama   # [Service] Environment="OLLAMA_HOST=0.0.0.0:11434" ; luego: sudo systemctl restart ollama
nano .env                    # LLM_PROVIDER=ollama, OLLAMA_MODEL=qwen3.5:4b (ver docs/despliegue.md)
make deploy-up               # build + Postgres + API + web (Caddy :80)
make deploy-seed             # carga data/oficial
make demo-check              # /health y /api/menu a traves de Caddy
ip -4 addr show | grep inet  # IP de la laptop en la LAN
```
Desde otra máquina: `LAPTOP=usuario@host scripts/desplegar-laptop.sh`.

**Celulares.** Conectados al mismo Wi-Fi o al hotspot de la laptop/otro celular, abren `http://<IP-de-la-laptop>/` (sin puerto; Caddy escucha en el 80). Con hotspot propio de la laptop la IP suele ser `10.42.0.1`.

**Prueba offline.** Con todo arriba, apagar el acceso a internet del router (o desconectar el cable del módem) sin apagar la red local: los celulares siguen usando la app, y la recomendación cae de Workers AI a Ollama y, si Ollama tarda más de 12 s, a la plantilla determinista. Verificar con `make demo-check` y un pedido completo.

## Cómo correr la demo (escenario oficial)
```bash
make demo-reset                 # estado inicial oficial
# En vivo: /admin registra 56 Bs/kg para INS-01; /mesero carga PED-101, 102 y 103
make demo-run                   # alternativa automática para ensayo
```

## IA: qué usa IA y qué no
Ver `docs/plan/06-ia-y-ml.md`. Resultados de evaluación: `evals/resultados.md`.

## Datos
Paquete oficial (`data/oficial/`), historia sintética etiquetada (`data/sintetico/`), precios públicos WFP (`data/externa/`). Ver `data/README.md`.

## Declaración de uso de IA
`docs/declaracion-uso-ia.md`
