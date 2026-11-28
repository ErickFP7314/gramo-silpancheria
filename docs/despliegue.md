# Despliegue en la laptop de la demo (F12)

## Arquitectura
```
celulares / tablet --HTTP :80--> Caddy (web) --/api/*, /health--> api (uvicorn x2) --> db (Postgres 17)
                                  |  estaticos + SPA fallback           |
                                  |                                     +--> host.docker.internal:11434 (Ollama nativo)
                           (opcional) cloudflared --> Caddy
```
Compose, perfil `app` (db siempre; api y web con el perfil), perfil `tunnel` (cloudflared). `make up` sigue levantando solo db y mqtt para desarrollo.

## Presupuesto de memoria (7,6 GiB)
| Pieza | Limite |
|---|---|
| Ollama nativo (qwen3.5:4b cargado) | ~3,5 GB |
| db (Postgres, shared_buffers 128 MB) | 512 MB |
| api (2 workers) | 768 MB |
| web (Caddy) | 128 MB |
| tunnel (opcional) | 128 MB |
| Sistema + navegador | resto (~1,2 GiB libres medidos con Ollama cargado) |

Ollama medido: ~3,7 tokens/s y 42 s de carga en frio. Por eso el timeout del LLM es corto (`LLM_TIMEOUT_S=12`) y luego cae a la plantilla. Calentar el modelo antes de la demo: `ollama run qwen3.5:4b "hola"`.

## Variables (`.env` en la raiz de la laptop, git-ignorado; nunca se sube)
| Variable | Uso | Valor para la demo |
|---|---|---|
| `DATABASE_URL` | Solo desarrollo local; en el contenedor lo fija compose (`db:5432`). Override: `API_DATABASE_URL` | no hace falta |
| `POSTGRES_PASSWORD` | clave de Postgres (por defecto `cba_local`, solo LAN de demo) | opcional |
| `LLM_PROVIDER` | `workers_ai` / `ollama` / `plantilla` | `ollama` (sin internet) |
| `LLM_MODEL` | modelo del proveedor (se pasa al contenedor) | segun proveedor |
| `LLM_TIMEOUT_S` | espera maxima antes de la plantilla | `12` |
| `CF_ACCOUNT_ID`, `CF_API_TOKEN` | Cloudflare Workers AI (solo con internet) | opcionales |
| `OLLAMA_URL` | en el contenedor lo fija compose a `http://host.docker.internal:11434`. Override: `API_OLLAMA_URL` | no hace falta |
| `OLLAMA_MODEL` | modelo Ollama | `qwen3.5:4b` |
| `CORS_ORIGINS` | origenes permitidos (la web va al mismo origen; solo APK/otros origenes) | opcional |
| `CF_TUNNEL_TOKEN` | token del tunel con nombre | opcional |
| `WEB_PORT` / `WEB_BIND` | puerto/interfaz de Caddy (80 / 0.0.0.0) | por defecto |

Nota: el codigo actual de la API lee `DATABASE_URL`, `LLM_PROVIDER`, `LLM_TIMEOUT_S`, `CF_*` y `OLLAMA_*`; las demas se ignoran sin error.

## Ollama nativo accesible desde Docker
Ollama escucha por defecto solo en 127.0.0.1 y el contenedor no lo alcanza. Hacer una vez:
`sudo systemctl edit ollama` y escribir `[Service]` + `Environment="OLLAMA_HOST=0.0.0.0:11434"`, luego `sudo systemctl restart ollama`. Esto expone Ollama en la LAN: aceptable en la red de la demo; fuera de ella, bloquear el 11434 con el firewall.

## Desplegar y verificar
```bash
make deploy-up && make deploy-seed && make demo-check
make deploy-logs      # seguir logs
make deploy-down      # apagar (datos se conservan en el volumen cba-pgdata)
```
Remoto: `LAPTOP=usuario@host scripts/desplegar-laptop.sh` (pide clave ssh o contrasena; no se guardan).
Prueba de SSE a traves de Caddy: `curl -N http://localhost/api/alertas/stream` (llegan eventos/latidos sin esperar al cierre).

## Tunel
- **Con nombre** (soporta SSE): crear el tunel en Cloudflare Zero Trust con servicio `http://web:80`, poner el token en `.env` (`CF_TUNNEL_TOKEN`) y `docker compose -f infra/docker-compose.yml --profile app --profile tunnel up -d`.
- **Rapido** (sin cuenta ni dominio): `cloudflared tunnel --url http://localhost:80`. Da una URL `trycloudflare.com` temporal. **No soporta SSE**: la web cae a polling y sigue funcionando, con unos segundos de retraso.
