# 08 · Servicios, alternativas y presupuesto

Precios aproximados a noviembre de 2026; confirmar al contratar.

## Cada servicio con su alternativa paga y su alternativa de código abierto
| Necesidad | Recomendado para el MVP | Alternativa administrada (pago) | Alternativa open source / gratis | Si no pagamos nada |
|---|---|---|---|---|
| Servidor | **Laptop de 8 GB para la demo en vivo; servidor propio de 8 GB / 400 GB para la URL pública** | VPS 4-8 GB (~USD 5-15/mes), Railway, Fly.io | Coolify o Dokploy como "PaaS" sobre el mismo servidor | Laptop + video de respaldo |
| Base de datos | **PostgreSQL 17 en docker** | Neon / Supabase (planes gratis limitados) | SQLite (un solo local) | Igual (gratis) |
| HTTPS y proxy | **Caddy** (certificados automáticos) | Cloudflare (gratis) | Nginx, Traefik | Igual |
| URL pública sin abrir puertos | **Cloudflare Tunnel con nombre** (gratis; requiere dominio en Cloudflare; el túnel rápido no soporta SSE) | ngrok de pago | Tailscale Funnel, frp | Quick tunnel de Cloudflare (URL temporal) |
| LLM | **GLM-4.7-Flash en Cloudflare Workers AI** (gratis hasta 10 000 neuronas/día) | Claude Haiku 5.5 vía API (crédito mínimo USD 5) | **Ollama + Qwen3.5 4B** (local) | Solo Ollama local (más lento) o explicación por plantilla |
| Pronóstico | **statsforecast** | TimeGPT (Nixtla, pago) | Chronos-Bolt, TimesFM | Igual (gratis) |
| Mensajería IoT | **Mosquitto** | HiveMQ Cloud, AWS IoT Core | EMQX | Igual (gratis) |
| Tiempo real | **SSE en la API** | Pusher, Ably | Centrifugo | Polling cada 2 s |
| Autenticación | **PIN por rol + argon2** | Clerk, Auth0 | Keycloak, Authentik | Igual |
| Errores y monitoreo | **structlog + Uptime Kuma** | Sentry, Better Stack | GlitchTip, Grafana + Loki | Logs en archivo |
| Respaldos | **pg_dump + restic** a disco del servidor | Backblaze B2 / Cloudflare R2 (~USD 0,006-0,015 por GB-mes) | restic a segundo disco | pg_dump local |
| CI | **GitHub Actions** (gratis en repos públicos) | — | Woodpecker, Gitea Actions | Correr `make check` a mano |
| Facturación SIAT (futuro) | Proveedor certificado | Suscripción mensual (cotizar) | Sistema propio homologado ante el SIN | No facturar desde el sistema |
| Hardware IoT (futuro; descartado del MVP) | ESP32 + HX711 + celda | Balanza comercial con RS-232/USB | Firmware ESPHome/Tasmota | Simulador |
| Dominio | Opcional (~USD 10-15/año) | — | Subdominio gratis del túnel | Sin dominio |

## Escenarios de costo
| Escenario | Qué incluye | Costo |
|---|---|---|
| **Cero** | Todo en el servidor propio, LLM local, túnel gratis | **USD 0**. Riesgo: LLM local lento; mitigación: pre-generar explicaciones |
| **Mínimo recomendado (elegido 28/11)** | Lo anterior + Workers AI en su plan gratuito | **USD 0**; USD 5 solo si se agrega Claude Haiku como alternativa |
| Piloto con 1 restaurante (post-evento) | Servidor en el local o VPS pequeño + API + respaldo externo | USD 0-15/mes |
| SaaS con 100 restaurantes | VPS 16 GB + Postgres administrado + LLM + respaldos + monitoreo | ~USD 150-250/mes (≈ USD 2/restaurante) |

Consumo de LLM estimado: ~USD 0,0005 por recomendación con Haiku 5.5; 20 recomendaciones/día ≈ USD 0,27/mes por local. El costo dominante del SaaS es la base de datos y el soporte, no la IA.

## Sostenibilidad (rúbrica F)
- **Usuarios:** dueño/administrador (decide), cajero/mesero (registra), cocina/barra (prepara). Primer segmento: silpancherías y restaurantes de comida tradicional de Cochabamba con 1-3 locales.
- **Modelo:** suscripción mensual en bolivianos por local (precio a validar con 5 dueños), instalación local opcional; o plan gratis sin IA y plan pago con recomendaciones e IoT. Referencia de mercado: Fudo publica su plan Advanced a USD 35/mes ([GetApp](https://www.getapp.com/all-software/a/fudo/)); Loyverse tiene POS gratis e inventario avanzado pago ([Loyverse](https://loyverse.com/advanced-inventory)).
- **Mantenimiento:** un solo docker compose, migraciones versionadas, respaldos automáticos, actualizaciones remotas por el túnel; el harness y las pruebas del escenario evitan regresiones.
