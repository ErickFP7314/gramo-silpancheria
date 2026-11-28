# 03 · Arquitectura: decisiones, porqué, alternativas y cómo escala

Diagrama y módulos para agentes: `docs/agents/arquitectura.md`. Registro formal: `docs/DECISIONS.md`.

## Vista general
Local-first: todo corre en un servidor del restaurante (o el de 8 GB del equipo) con docker compose. Internet solo mejora (LLM en la nube, acceso remoto del dueño), no es requisito.

```
Celulares/tablets (PWA) ──LAN/HTTPS──► Caddy ──► API FastAPI (monolito modular) ──► PostgreSQL 17
                                                   │  ├─ SSE (comandas, alertas)
                                                   │  ├─ statsforecast (pronóstico)
                                                   │  └─ LlmClient ──► GLM-4.7-Flash en Workers AI (en línea) | Ollama qwen3.5:4b (local) | plantilla
(IoT descartado del MVP el 28/11; queda como futuro)
Acceso del jurado/dueño ◄── Cloudflare Tunnel con nombre desde el servidor de casa (la demo en vivo corre en la laptop)
```

> Actualización 28/11: ver `13-informe-decisiones-pitch-y-jurado.md` (demo en la laptop, túnel con nombre, GLM-4.7-Flash, IoT fuera, diseño B «Peltre» con tema oscuro e i18n).

## Decisiones (resumen)
| # | Decisión | Por qué | Alternativa | Cómo escala |
|---|---|---|---|---|
| D01 | Backend Python 3.12 + FastAPI; frontend React + Vite + TS (PWA) | El dominio es numérico (Decimal nativo) y la IA vive en Python (statsforecast, sklearn, LLM SDKs): un solo lenguaje en el backend, menos servicios en 9 h | TS full (NestJS/Next) + servicio Python para ML, si el equipo domina TS | Workers uvicorn horizontales detrás de Caddy; módulos separables a servicios |
| D02 | Monolito modular hexagonal | Transacción única pedido+inventario; modularidad visible para el jurado | Microservicios (prematuro) | Extraer `ia` o `iot` a servicio cuando su carga lo pida |
| D03 | PostgreSQL 17 | Transacciones, `FOR UPDATE`, JSONB, LISTEN/NOTIFY; estándar | SQLite (WAL) para un solo local sin docker | Un esquema por restaurante o columna `tenant_id` + RLS; réplicas de lectura |
| D04 | Decimal + HALF_UP, unidades base g/ml/unid | Exactitud al centavo/gramo; evita 9.54 vs 9.55 | Enteros en miligramos/centavos | Igual a cualquier escala |
| D05 | Kardex append-only + saldo materializado + bloqueo ordenado | Auditable, concurrente, cuadra siempre | Solo saldo (pierde historia) | Particionar movimientos por mes |
| D06 | Descontar al confirmar pedido; reverso al cancelar | La hora pico necesita stock real al instante | Descontar al "Listo" (más fiel al consumo, peor visibilidad) | Igual |
| D07 | Stock negativo permitido con alerta | El saldo teórico puede estar mal; no se bloquea una venta real | Bloquear venta | Configurable por insumo |
| D08 | Margen con costo de reposición; contable con promedio ponderado (could) | Lo pide el jurado y coincide con DS 24051 art. 9 | PEPS por lotes | PEPS cuando haya lotes/vencimientos |
| D09 | SSE para tiempo real | Unidireccional, simple, pasa proxies, reconecta solo | WebSocket, polling 2 s, Centrifugo | Broker de eventos (Redis/NATS) si hay varias instancias |
| D10 | IA propone, humano aprueba; LLM solo explica | Rúbrica E; evita alucinaciones en números | LLM agente con permisos (riesgoso) | Políticas de autoaprobación por umbral, auditadas |
| D11 | statsforecast + baselines; Chronos-Bolt opcional | Rápido en CPU, explicable, con intervalos | Prophet, LightGBM, TimeGPT (pago) | Modelo global multi-restaurante (LightGBM/Chronos) |
| D12 | LLM híbrido: GLM-4.7-Flash (Workers AI, gratis) en línea, Ollama local sin internet, plantilla de respaldo | Calidad en la demo + bono Edge | Solo local (más lento) o solo nube (sin bono) | Router por costo/latencia; caché de prompts |
| D13 | Historia sintética etiquetada | 4 pedidos no alcanzan para nada; reglamento permite sintético identificado | Esperar datos reales | Reentrenar con datos reales del local |
| D14 | IoT por MQTT → conteos, nunca kardex directo | Sensores fallan y derivan; el kardex es contable | HTTP POST desde ESP32 | EMQX/HiveMQ, un topic por local |
| D15 | Despliegue local-first con Caddy + Cloudflare Tunnel | Funciona sin internet en el local; URL pública sin abrir puertos | VPS/PaaS (Railway, Fly) | Mismo compose en VPS por restaurante o SaaS multi-tenant |
| D16 | i18n ES/EN desde F00 | Bono barato; turismo en Cochabamba | Solo español | Más idiomas = más archivos |
| D17 | Montos como string en la API | JSON/JS pierde precisión con números | Enteros en centavos | Igual |

## Presupuesto de memoria del servidor de 8 GB
| Proceso | RAM aprox. | Nota |
|---|---|---|
| Sistema + docker | 0,8-1 GB | |
| PostgreSQL 17 (`shared_buffers=256MB`) | 0,5-1 GB | límite 1 GB en compose |
| API FastAPI (2 workers) + statsforecast | 0,4-0,8 GB | pronóstico corre en segundos |
| Caddy + web estática + Mosquitto | < 0,2 GB | |
| Ollama con modelo 4B cuantizado | 3-5 GB | perfil `ia-local`; 1 modelo cargado, 1 petición a la vez |
| Chronos-Bolt (opcional, PyTorch CPU) | ~1 GB | no cargarlo a la vez que Ollama |
| **Total** | **~6-7,5 GB** | cabe; 400 GB de disco sobran (modelos 3-5 GB, base < 1 GB) |

## Seguridad y operación
PIN por rol con argon2, cookie httpOnly, CORS cerrado, validación Pydantic, secretos en `.env`, logs estructurados sin datos personales, `pg_dump` antes del congelamiento, healthcheck público. Detalle: `docs/agents/seguridad-y-datos.md`.
