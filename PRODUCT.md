# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

- App (por construir): React + Vite + TypeScript como PWA, Tailwind, i18next ES/EN; API FastAPI + PostgreSQL. Decidido en `docs/plan/03-arquitectura.md`.
- Mockups de diseño: HTML estático, una página por propuesta (respuesta del equipo, 2026-11-28).

## Users

- **Mesero/caja.** Usa su celular entre mesas y en el mostrador. Elige "Mesa N" o "Para llevar", toca productos, ve el total y confirma.
- **Cocina y barra.** Usan una tablet o laptop en la estación, con las manos ocupadas. Ven solo lo suyo: platos en cocina, bebidas en barra. Mueven cada tarjeta Pendiente → En preparación → Listo.
- **Dueño/administrador.** Usa una laptop o el proyector en la demo. Mira ventas, alertas de stock, márgenes antes/después de un cambio de precio, el kardex y las recomendaciones de la IA, que aprueba, edita o rechaza.

## Product Purpose

Gramo (nombre de trabajo, decisión 15) gestiona la "Silpanchería El Valle", un restaurante de Cochabamba con 5 productos y 13 insumos. Conecta pedido → comanda → descuento de inventario en g/ml/unid → costo y margen en tiempo real → recomendación de compra y precio. Se considera éxito si:
- el escenario del jurado da exactamente los números esperados (carne 440 g, naranja 500 g, 2 alertas, márgenes 55,3 / 51,4 / 52,6 %);
- el dueño entiende en segundos qué cambió y qué decidir.

## Positioning

Exactitud al gramo y al centavo, demostrable: Decimal con redondeo comercial y un kardex auditable. La IA se mide contra la regla tradicional min-max con los mismos casos. La IA propone y el dueño decide. Usa contabilidad boliviana real: costo de reposición (DS 24051 art. 9), y margen después de IVA 13 % e IT 3 %. Funciona en el local incluso sin internet.

## Operating Context

- Hackathon CBA 2026, sábado 28/11.
  - Demo: 3 min + 2 min de preguntas.
  - Hay que congelar el código 30 min antes del pitch.
- Escenario en vivo:
  1. El proveedor PROV-01 sube la carne de 48 a 56 Bs/kg.
  2. Entran casi a la vez los pedidos #101 (mesa), #102 (para llevar) y #103.
  3. Cocina recibe solo platos y barra solo bebidas.
  4. Se descuentan 8 envases.
  5. Aparecen alertas de carne y naranja.
- Local con Wi-Fi poco confiable; servidor de 8 GB en la LAN.

## Capabilities and Constraints

- Productos y precios:

  | Producto | Precio | Margen antes → después de la subida |
  |---|---|---|
  | Silpancho Clásico Cochabambino | 28 Bs | 59,3 → 55,3 % |
  | Silpancho Especial (Doble Huevo y Extra Carne) | 35 Bs | 56,0 → 51,4 % |
  | Trancapecho (Silpancho en Pan) | 22 Bs | 56,6 → 52,6 % |
  | Jugo de Naranja Natural 400 ml | 10 Bs | — |
  | Soda / Gaseosa Personal 500 ml | 8 Bs | — |

- Un plato para llevar suma un envase.
- El stock negativo se permite, con alerta.
- Descontar inventario, costear y alertar es determinista. La IA solo pronostica y explica.
- Toda recomendación tiene estado: propuesta / aprobada / editada / rechazada.
- Sin facturación SIAT, sin cobro/QR.
- Toda la UI en español e inglés (bono) y con tema claro y oscuro.

## Brand Commitments

- Diseño elegido por el equipo el 2026-11-28: propuesta B «Peltre» (`docs/diseno/propuestas/b-peltre.html`), con tema oscuro y toda la interfaz en español e inglés. Sistema en `DESIGN.md`.

## Evidence on Hand

- Datos oficiales: `data/oficial/*.csv`.
- Escenario dorado: `evals/escenario_oficial.json`.
- Precios WFP de Cochabamba: `data/externa/wfp/` (carne de 28,9 a 57,2 Bs/kg entre ene-2024 y oct-2026).
- La historia de ventas es mínima. La historia sintética debe ir etiquetada como tal.
- No hay testimonios, clientes, logos ni fotos reales del local. No se inventan.

## Product Principles

1. Cada número se puede rastrear hasta un movimiento de kardex o una regla.
2. Cada pantalla muestra solo lo que su perfil necesita, legible a distancia y con las manos ocupadas.
3. La IA propone y el humano decide, con el porqué visible.
4. Lo sintético siempre se ve sintético.

## Accessibility & Inclusion

- Las pantallas de cocina y barra se leen a 1-2 m, con buena luz de cocina.
- Botones táctiles de al menos 44 px para el mesero.
- Respetar `prefers-reduced-motion`.
