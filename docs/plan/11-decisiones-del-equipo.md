# 11 · Decisiones que debe tomar el equipo (20 minutos, antes de F00)

Cada pregunta tiene una recomendación y un valor por defecto: si no hay acuerdo en 2 minutos, se usa el defecto.

| # | Pregunta | Recomendación (defecto) | Alternativa |
|---|---|---|---|
| 1 | ¿Lenguaje del backend? | Python + FastAPI (IA y Decimal nativos) | TypeScript (NestJS) + servicio Python para ML, si ambos dominan TS |
| 2 | ¿Dónde corre la demo: servidor de 8 GB o laptop? | Servidor con Cloudflare Tunnel + laptop idéntica como respaldo | Solo laptop |
| 3 | ¿El servidor tiene IP pública, docker y salida a internet? ¿Quién tiene acceso? | Averiguar hoy; si no, laptop | — |
| 4 | ¿Qué opciones de IA del reto cubrimos? | 1 compras + 4 precios, con 2 demanda como base; 3 anomalías si hay IoT | Solo 1 + 2 |
| 5 | ¿LLM en la nube, local o ambos? ¿Quién pone la tarjeta para USD 5? | Ambos: Claude Haiku 5.5 en línea + Ollama local | Solo local (USD 0) |
| 6 | ¿Qué bono perseguimos? | Inglés seguro + offline/Edge con LLM local | Solo inglés |
| 7 | ¿Cuándo se descuenta inventario? | Al confirmar el pedido, con reverso al cancelar | Al marcar "Listo" |
| 8 | ¿Se permite stock negativo? | Sí, con alerta; nunca bloquear una venta | Bloquear |
| 9 | ¿Margen a costo de reposición o contable? | Reposición en pantalla (lo pide el jurado); contable como extra | Solo reposición |
| 10 | ¿Mostramos margen con IVA/IT? | Sí, como pestaña "margen real" (F14) con supuestos visibles | No |
| 11 | ¿Aceptamos generar historia sintética? ¿Con qué volúmenes? | Sí, 12 semanas, volúmenes de `data/sintetico/SUPUESTOS.md`, etiquetada | Esperar datos reales |
| 12 | ¿Cuál es la "regla tradicional" oficial? | Min-max (reponer hasta 2× el mínimo) + precio fijo hasta revisión mensual | Punto de reorden clásico |
| 13 | ¿Qué IoT hay realmente y quién lo integra? | Preguntar a la organización; persona A; simulador por defecto | Ignorar IoT |
| 14 | ¿Repo: nombre, visibilidad y quién lo crea? ¿`git init` ahora? | Ya empezó el evento (20:15): crear ya, público, primer commit = harness + docs | Privado con jurado invitado |
| 15 | ¿Nombre del producto? | "Gramo" (de trabajo) | Otro |
| 16 | ¿Quién presenta y quién maneja la demo? | B presenta, A maneja admin; mesero en un celular extra | Al revés |
| 17 | ¿Dispositivos de la demo? | 2 celulares (meseros), 1 tablet/laptop (cocina y barra en pestañas), laptop proyectada (admin) | Todo en una laptop |
| 18 | ¿Horario de sueño? | Dormir de 01:00 a 07:00 | Trasnochar (no recomendado) |
| 19 | ¿Quién redacta la Declaración de uso de IA y cuándo? | B, en paralelo, cerrada antes de las 11:00 | — |
| 20 | ¿Qué pedimos a los organizadores esta noche? | Más historial, detalle IoT, servidor, hora exacta de congelamiento | — |

## Respuestas del equipo (sábado 28/11, ~01:30)

| # | Decisión tomada |
|---|---|
| Diseño | Propuesta B «Peltre» + tema oscuro + toda la interfaz en ES/EN (corregido: antes decía A por error) |
| 1 | Python 3.12 + FastAPI |
| 2 | La demo corre en la laptop de 8 GB, local, en el CBA. El servidor de casa publica la URL con un túnel de Cloudflare con nombre (el túnel rápido no soporta SSE) |
| 3/5 | LLM en línea: GLM-4.7-Flash en Cloudflare Workers AI (gratis, 10 000 neuronas/día). Sin internet: Ollama + Qwen3.5 4B en la laptop. Último recurso: plantilla. Claude Haiku queda opcional |
| 4/6 | Bono: inglés completo + funcionamiento sin internet |
| 7/8 | Descontar al confirmar con reverso al cancelar; stock negativo permitido con alerta |
| 11/12 | Historia sintética de 12 semanas etiquetada; regla tradicional min-max (hasta 2× el mínimo) y precio fijo hasta revisión mensual |
| 13 | IoT descartado del MVP (no está en la rúbrica) |
| 16 | Presentan todos; guion por persona en `13-informe-decisiones-pitch-y-jurado.md` |

**Pendientes con valor por defecto** (detalle en el doc 13, sección 5): crear el repo ya; volumen sintético base; dominio en Cloudflare; cuenta y token de Workers AI; laptop con Docker y modelo descargado; red de la demo; quién maneja cada pantalla; horario de sueño; responsable de la declaración de IA; nombre final; licencia.
