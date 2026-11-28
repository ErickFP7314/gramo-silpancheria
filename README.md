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
```bash
cp .env.example .env            # completar claves si se usa LLM en la nube
make up                         # Postgres y Mosquitto
make seed                       # datos oficiales del paquete
make dev                        # API :8000 y web :5173
```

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
