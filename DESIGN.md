---
name: Gramo
description: "Peltre con la paleta del logo de Gramo: estructura del diseño B (plato, borde = margen, colores de comida con trabajo fijo) sobre carbón y brasa naranja, con Baloo 2 + Nunito y fotos de cada plato e insumo, para el mesero, la cocina/barra, el tablero de costos y la aprobación de la IA."
colors:
  esmalte: "#fffaf3"
  esmalte-2: "#f6ebdd"
  blanco: "#ffffff"
  linea: "#ecdccb"
  tinta: "#1e1a21"
  tinta-2: "#5b4f55"
  cobalto: "#d24400"
  cobalto-osc: "#a83500"
  cobalto-cl: "#ffe3d2"
  cobalto-hover: "#ffd4bd"
  cobalto-texto: "#a83500"
  acento-texto: "#b83b00"
  sobre-relleno: "#ffffff"
  sobre-cobalto-2: "#ffffff"
  yema: "#ffb000"
  yema-cl: "#fff0c7"
  yema-texto: "#7a4b00"
  sobre-yema: "#1e1a21"
  locoto: "#c8102e"
  locoto-cl: "#fde2e6"
  locoto-texto: "#b00d27"
  locoto-borde: "#f4b9c2"
  verde: "#087f39"
  verde-cl: "#dcf5e5"
  verde-texto: "#087f39"
  pan: "#f65400"
  papa: "#ffd768"
  arroz: "#fffbf3"
  tomate: "#ff2a2a"
  cebolla: "#ce008e"
  trazo-sintetico: "#d9b8a0"
  esmalte-oscuro: "#141117"
  esmalte-2-oscuro: "#2a2530"
  blanco-oscuro: "#1e1a21"
  linea-oscuro: "#3a3340"
  cobalto-oscuro: "#d24400"
  cobalto-osc-oscuro: "#b83a00"
  cobalto-cl-oscuro: "#3d2015"
  cobalto-texto-oscuro: "#ffab7a"
  acento-texto-oscuro: "#ff8a4c"
  cobalto-hover-oscuro: "#4a2818"
  tinta-oscuro: "#fff6ec"
  tinta-2-oscuro: "#cbbdb3"
  locoto-cl-oscuro: "#3f1218"
  locoto-texto-oscuro: "#ff7b8a"
  locoto-borde-oscuro: "#6e2230"
  verde-cl-oscuro: "#103a22"
  verde-texto-oscuro: "#5ee08f"
  yema-cl-oscuro: "#3d2e08"
  yema-texto-oscuro: "#ffd36b"
typography:
  display:
    fontFamily: "'Baloo 2', 'Arial Rounded MT Bold', system-ui, sans-serif"
    fontSize: "34px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.03em"
    fontFeature: "tnum"
  headline:
    fontFamily: "'Baloo 2', 'Arial Rounded MT Bold', system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  title:
    fontFamily: "'Baloo 2', 'Arial Rounded MT Bold', system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  figure:
    fontFamily: "'Baloo 2', 'Arial Rounded MT Bold', system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  body:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14.5px"
    fontWeight: 400
    lineHeight: 1.55
    fontFeature: "tnum"
  body-strong:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 700
    lineHeight: 1.25
  station-line:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.2
  label:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "15px"
    fontWeight: 700
    lineHeight: 1
  caption:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "12.5px"
    fontWeight: 600
    lineHeight: 1.3
    fontFeature: "tnum"
  chip:
    fontFamily: "Nunito, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1
rounded:
  pill: "999px"
  plato: "50%"
  ventana: "22px"
  panel: "20px"
  tarjeta: "18px"
  fila: "16px"
  segmento: "14px"
  interno: "11px"
spacing:
  "1": "4px"
  "2": "6px"
  "3": "8px"
  "4": "10px"
  "5": "12px"
  "6": "14px"
  "7": "16px"
  "8": "18px"
  "9": "22px"
components:
  button-primary:
    backgroundColor: "{colors.cobalto}"
    textColor: "{colors.sobre-relleno}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 20px"
    height: "50px"
  button-primary-hover:
    backgroundColor: "{colors.cobalto-osc}"
    textColor: "{colors.sobre-relleno}"
  button-approve:
    backgroundColor: "{colors.verde}"
    textColor: "{colors.sobre-relleno}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "50px"
  button-secondary:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.tinta}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "50px"
  button-reject:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.locoto-texto}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "50px"
  button-quiet:
    backgroundColor: "{colors.esmalte-2}"
    textColor: "{colors.tinta}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "48px"
  button-inverse:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.esmalte}"
    rounded: "{rounded.pill}"
    padding: "10px 16px"
  chip-pending:
    backgroundColor: "{colors.cobalto-cl}"
    textColor: "{colors.cobalto-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-preparing:
    backgroundColor: "{colors.yema-cl}"
    textColor: "{colors.yema-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-ready:
    backgroundColor: "{colors.verde-cl}"
    textColor: "{colors.verde-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-proposed:
    backgroundColor: "{colors.cobalto-cl}"
    textColor: "{colors.cobalto-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-approved:
    backgroundColor: "{colors.verde-cl}"
    textColor: "{colors.verde-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-edited:
    backgroundColor: "{colors.yema-cl}"
    textColor: "{colors.yema-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-rejected:
    backgroundColor: "{colors.locoto-cl}"
    textColor: "{colors.locoto-texto}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-synthetic:
    backgroundColor: "{colors.esmalte-2}"
    textColor: "{colors.tinta-2}"
    typography: "{typography.chip}"
    rounded: "{rounded.pill}"
    padding: "7px 10px"
  chip-below-min:
    backgroundColor: "{colors.locoto}"
    textColor: "{colors.sobre-relleno}"
    rounded: "{rounded.pill}"
    padding: "4px 7px"
  delta-loss:
    backgroundColor: "{colors.locoto-cl}"
    textColor: "{colors.locoto-texto}"
    rounded: "{rounded.pill}"
    padding: "5px 7px"
  delta-zero:
    backgroundColor: "{colors.esmalte-2}"
    textColor: "{colors.tinta-2}"
    rounded: "{rounded.pill}"
    padding: "5px 7px"
  nav-shell:
    backgroundColor: "{colors.cobalto}"
    textColor: "{colors.sobre-cobalto-2}"
    height: "60px"
    padding: "0 22px"
  nav-tab-active:
    textColor: "{colors.sobre-relleno}"
  nav-badge:
    backgroundColor: "{colors.yema}"
    textColor: "{colors.sobre-yema}"
    rounded: "{rounded.pill}"
    padding: "4px 7px"
  panel:
    backgroundColor: "{colors.blanco}"
    rounded: "{rounded.panel}"
    padding: "16px 18px"
  ticket-card:
    backgroundColor: "{colors.blanco}"
    rounded: "{rounded.ventana}"
    padding: "16px"
  order-item:
    backgroundColor: "{colors.blanco}"
    rounded: "{rounded.tarjeta}"
    padding: "8px 10px"
  live-notice:
    backgroundColor: "{colors.blanco}"
    rounded: "{rounded.tarjeta}"
    padding: "12px 16px"
  segmented-track:
    backgroundColor: "{colors.esmalte-2}"
    rounded: "{rounded.segmento}"
    padding: "4px"
  segmented-on:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.interno}"
  table-chip:
    backgroundColor: "{colors.cobalto-cl}"
    textColor: "{colors.cobalto-texto}"
    rounded: "{rounded.pill}"
    padding: "8px 11px"
  forecast-tile-gramo:
    backgroundColor: "{colors.cobalto}"
    textColor: "{colors.sobre-relleno}"
    rounded: "{rounded.tarjeta}"
    padding: "14px"
  forecast-tile-rule:
    backgroundColor: "{colors.esmalte}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.tarjeta}"
    padding: "14px"
  price-option:
    backgroundColor: "{colors.esmalte}"
    rounded: "{rounded.tarjeta}"
    padding: "8px 12px"
  price-option-suggested:
    backgroundColor: "{colors.blanco}"
    rounded: "{rounded.tarjeta}"
    padding: "8px 12px"
  stock-rail:
    backgroundColor: "{colors.esmalte-2}"
    rounded: "{rounded.pill}"
    height: "12px"
  toggle:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.pill}"
    height: "44px"
    padding: "0 13px"
  toggle-hover:
    backgroundColor: "{colors.cobalto-cl}"
---

# Design System: Gramo


> **Revisión 28/11, 09:40: paleta del logo, tipografía y fotos.** El equipo adoptó el logo nuevo (silpancho humeante en un plato con borde brasa sobre carbón; `apps/web/public/logo-fuente.png`) y pidió que la app tome sus colores, conservando la estructura del diseño B. Desde esta revisión:
> - Se mantienen los **nombres** de los tokens para no tocar los componentes. Lo que cambia es su valor: `cobalto` es ahora la **brasa** del borde del logo (#d24400 en relleno; #f65400 → #e11b00 en el logo), y `esmalte` es la **clara de huevo** (#fffaf3) en claro y el **carbón** (#141117 / #1e1a21) en oscuro. Cuando este documento dice «Market Cobalt», léase «brasa». El texto naranja usa `acento-texto` / `cobalto-texto`, nunca el relleno, por contraste.
> - Los colores de comida salen del logo: yema #ffb000, papa #ffd768, carne/pan #f65400, tomate #ff2a2a, cebolla #ce008e, verde #00c853 (en texto, #087f39 por contraste).
> - **Tipografía:** Baloo 2 (redonda, de letrero de comida, para títulos y cifras) y Nunito (texto, cálida y legible, con cifras tabulares). Reemplazan a Unbounded y Figtree.
> - **Fotos:** cada plato e insumo se muestra con una foto circular (`<Foto id>`; `apps/web/public/fotos/<id>.jpg`, Wikimedia Commons con licencias libres, créditos en `public/fotos/CREDITOS.md`). La foto acompaña al nombre, no lo reemplaza; su anillo toma el color de comida del producto o `locoto` si el insumo está bajo el mínimo.
> - Íconos de la web, la PWA y el APK salen del mismo logo (`scripts/iconos-pwa.mjs`, `scripts/make-android-icons.ts`).

Source of truth: `docs/diseno/propuestas/b-peltre.html` (proposal B "Peltre", chosen by the team on 2026-11-28). This file records the **app** system shown inside that page's device screens: the waiter phone, the kitchen and bar displays, and the admin laptop (costs and recommendation). The page itself is a scroll showcase. Its device frames, exploded silpancho hero and scroll rotation are **presentation only** (see the end of Components). They are not app components.

Theme and language are binding features. Every token has a light and a dark value (F20). Every string exists in Spanish and English (F13).

## Overview

**Creative North Star: "The Market Enamel Plate"**

Gramo looks like the enamel plates and mugs at a Cochabamba market stall. The ground is blue-white enamel. Things that hold and frame are cobalt, like the plate rim. Food colors are reserved for food: breadcrumb gold for the breaded beef, potato yellow, rice white, tomato, purple onion, egg yolk. Each one marks a product or an ingredient, never decoration. Corners are soft like pressed enamel. Titles and big figures use a wide, rounded sign-painter letter (Baloo 2). Everything else is plain, readable Nunito with tabular numerals.

The signature is **the cost drawn as a plate** (the *platito*). The inner arcs, in food colors, show what a dish's cost is made of. The outer cobalt rim arc is the margin that is left. When beef goes up, the rim gets thinner. The owner sees at a glance what each plate is made of, down to the gram, and how much margin stays on the rim.

Density follows the role. The waiter phone is compact, with one tap per plate and the total always at the bottom. The kitchen and bar displays are big and calm, readable from 1-2 m with busy hands. The admin laptop is the densest screen, with panels on an enamel ground. The dark theme is navy enamelware ("peltre azul marino"), not a grey inversion. The ground turns deep navy, and cobalt and the food tints keep their jobs.

**Key Characteristics:**
- Blue-white enamel ground (`esmalte`) with raised surfaces (`blanco`) and hairline dividers (`linea`); navy enamel in dark.
- Cobalt is the frame: shell, navigation, primary action, margin.
- Fixed color jobs: locoto red = below minimum or loss; yolk = happening now; green = ready or approved; food tints = product identity.
- Fill tokens and text-safe tokens are separate, so dark mode passes contrast.
- Baloo 2 for titles and figures only; Nunito for everything else; all numbers tabular.
- Pills for actions and chips; soft 16-22px corners for cards and panels; circles for plates.
- Mostly flat: depth comes from tone and inset rings, with only two small shadows.

## Colors

The palette is enamel and cobalt plus a pantry of food tints, and every color has a single job.

### Primary
- **Market Cobalt** (`cobalto`): the plate rim. Used for the admin top bar, primary buttons ("Enviar pedido", "Empezar"), the active station filter, the stepper "+" button, the ring around every mini plate, the margin arc of the platito, the default stock rail fill, the Gramo forecast tile and the focus ring. It is also the selected ring on an order item (2px inset).
- **Deep Cobalt** (`cobalto-osc`): hover and pressed state of cobalt fills.
- **Cobalt Wash** (`cobalto-cl`): light cobalt for the "Pendiente" and "Propuesta" chips, the table chip ("Mesa 3"), and hover backgrounds on toggles and links. `cobalto-hover` is a stronger wash for hovering an element that already sits on `cobalto-cl`.

### Secondary (state colors with fixed jobs)
- **Egg Yolk** (`yema`): "happening now". Used for the active-tab indicator in the admin bar, count badges on tabs, the yellow ring of the live notice ("12:05 Frigorífico del Valle subió la carne…") and text selection. Text on a yolk fill always uses `sobre-yema` (dark ink in both themes). The wash `yema-cl` with `yema-texto` is the "En preparación" and "Editada" chip and the takeaway container notice ("8 envases").
- **Locoto Red** (`locoto`): below minimum and loss. Used for the solid "BAJO MÍNIMO" chip, the stock rail fill of an ingredient under its minimum, negative margin deltas (wash `locoto-cl` with `locoto-texto`), the "Rechazada" chip, the risk line in the rule tile, and the reject button (text `locoto-texto`, ring `locoto-borde`).
- **Ready Green** (`verde`): ready and approved. Used for the "Marcar listo" and "Aprobar" buttons, the "Listo" and "Aprobada" chips (wash `verde-cl` with `verde-texto`), and the ring and tag of the suggested price option.

### Tertiary (food tints: product and ingredient identity)
- **Breadcrumb Gold** (`pan`): breaded beef and the Silpancho Clásico.
- **Potato** (`papa`): potatoes and sides; the Trancapecho.
- **Rice White** (`arroz`): rice.
- **Tomato** (`tomate`): tomato in the sarza.
- **Purple Onion** (`cebolla`): onion and the sarza; drinks (soda).
- Yolk (`yema`) also identifies the egg and the Silpancho Especial, but only inside a plate (mini plate dot, platito arc). Outside a plate, yolk means "happening now".

Food tints appear only inside a plate shape: the 44px mini plate on order items, and the inner arcs of the platito. They never color text, buttons or backgrounds. Food tints do not change between themes; enamel sits under them in both.

### Neutral
- **Enamel** (`esmalte`): the page and screen ground; also the inner tiles that sit inside a panel (rule tile, price options).
- **Enamel Shadow** (`esmalte-2`): the segmented-control track, quiet buttons ("Entregado"), route chips, the stepper "−" button, zero deltas, the stock rail track and the synthetic chip.
- **Raised Enamel** (`blanco`): panels, tickets, order items, headers and footers. In dark mode it is navy (`#14213b`), not white. For literal white text on a fill, use `sobre-relleno`.
- **Hairline** (`linea`): 1px dividers between rows, header and footer borders, and the 1.5px ring of the secondary button and toggles.
- **Enamel Ink** (`tinta`): primary text and the 2px minimum marker on the stock rail.
- **Faded Ink** (`tinta-2`): secondary text, captions, units, metadata, inactive tabs and filters.
- **On-Fill White** (`sobre-relleno`, `#ffffff` in both themes): text and icons on cobalt, green and locoto fills.
- **On-Cobalt Faded** (`sobre-cobalto-2`, `#cfdcf4` in both themes): inactive tabs, the user line and secondary labels on the cobalt shell and the cobalt forecast tile.
- **Synthetic Stroke** (`trazo-sintetico`): the 1.5px dashed border of the "Ejemplo sintético" chip.

### Text-safe tokens

Fill tokens and text tokens are separate on purpose. In light mode some pairs are equal (`acento-texto` = `cobalto`, `locoto-texto` = `locoto`). In dark mode the text tokens lighten (`cobalto-texto` `#a9c4f5`, `acento-texto` `#86abf0`, `locoto-texto` `#ff8a7a`, `verde-texto` `#6fd38a`, `yema-texto` `#f7c766`), while the fills stay saturated under white text. Measured: every text-safe pair passes 4.5:1 in both themes (dark: 6.8-8.8:1; light locoto and green on their washes are the tightest at 4.5:1).

| Use | Token |
|---|---|
| Accent text on enamel or surface (hero figure, margin figure) | `acento-texto` |
| Text on `cobalto-cl` (chips, table chip, link hover) | `cobalto-texto` |
| Loss/below-min text, reject label | `locoto-texto` |
| Ready/approved text on `verde-cl` | `verde-texto` |
| Preparing/edited text on `yema-cl` | `yema-texto` |
| Text on a `yema` fill | `sobre-yema` |
| Text on a `cobalto`, `verde` or `locoto` fill | `sobre-relleno` |

### Theme token table (CSS custom properties, Tailwind)

The CSS custom property name is the token name (`--esmalte`, `--cobalto-texto` …). Light values sit on `:root`. Dark values apply under `:root[data-theme="dark"]`, and under `@media (prefers-color-scheme: dark)` when `data-theme` is absent (system). `data-theme="light"` forces light. Rows without a dark value keep the light value.

| Token | Light | Dark | Tailwind (`@theme inline`) | Job |
|---|---|---|---|---|
| `--esmalte` | #f6f8fc | #0d1628 | `bg-esmalte` | screen ground |
| `--esmalte-2` | #e8edf6 | #1b2a47 | `bg-esmalte-2` | tracks, quiet fills |
| `--blanco` | #ffffff | #14213b | `bg-blanco` | raised surface |
| `--linea` | #d6deeb | #2a3c62 | `border-linea` | dividers, rings |
| `--tinta` | #13233f | #eef3ff | `text-tinta` | primary text |
| `--tinta-2` | #4b5b78 | #a9b7d3 | `text-tinta-2` | secondary text |
| `--cobalto` | #1c4fa3 | #2857b0 | `bg-cobalto` | shell, primary, margin |
| `--cobalto-osc` | #123a7c | #1f4790 | `bg-cobalto-osc` | cobalt hover |
| `--cobalto-cl` | #dfe8f7 | #1d3563 | `bg-cobalto-cl` | cobalt wash |
| `--cobalto-hover` | #cad9f2 | #26437a | `bg-cobalto-hover` | wash hover |
| `--cobalto-texto` | #123a7c | #a9c4f5 | `text-cobalto-texto` | text on wash |
| `--acento-texto` | #1c4fa3 | #86abf0 | `text-acento-texto` | accent text |
| `--sobre-relleno` | #ffffff | #ffffff | `text-sobre-relleno` | text on fills |
| `--sobre-cobalto-2` | #cfdcf4 | #cfdcf4 | `text-sobre-cobalto-2` | faded text on cobalt |
| `--yema` | #f2a516 | #f2a516 | `bg-yema` | happening now |
| `--yema-cl` | #fdeccb | #3a2a08 | `bg-yema-cl` | yolk wash |
| `--yema-texto` | #7a4b00 | #f7c766 | `text-yema-texto` | text on yolk wash |
| `--sobre-yema` | #13233f | #13233f | `text-sobre-yema` | text on yolk fill |
| `--locoto` | #c62d1d | #c62d1d | `bg-locoto` | below min, loss |
| `--locoto-cl` | #fbe3df | #3d1612 | `bg-locoto-cl` | loss wash |
| `--locoto-texto` | #c62d1d | #ff8a7a | `text-locoto-texto` | loss text |
| `--locoto-borde` | #f2c2bb | #6a2a22 | `ring-locoto-borde` | reject ring |
| `--verde` | #237a39 | #237a39 | `bg-verde` | ready, approve |
| `--verde-cl` | #ddf0e1 | #15361f | `bg-verde-cl` | ready wash |
| `--verde-texto` | #237a39 | #6fd38a | `text-verde-texto` | ready text |
| `--pan` | #c98a2b | #c98a2b | `bg-pan` | beef, Clásico |
| `--papa` | #e3c27a | #e3c27a | `bg-papa` | potato, Trancapecho |
| `--arroz` | #fbfaf3 | #fbfaf3 | `bg-arroz` | rice |
| `--tomate` | #e2553a | #e2553a | `bg-tomate` | tomato |
| `--cebolla` | #7d2e68 | #7d2e68 | `bg-cebolla` | onion, drinks |
| `--trazo-sintetico` | #9fb3d6 | #9fb3d6 | `border-trazo-sintetico` | synthetic dashed border |

Tailwind wiring (v4): declare the variables in `src/styles/tokens.css`, then map each one in `@theme inline { --color-esmalte: var(--esmalte); … }`. With Tailwind v3, use `theme.extend.colors = { esmalte: 'var(--esmalte)', … }`. Fonts map to `--font-letrero` (Baloo 2 stack) and `--font-texto` (Nunito stack). Because the variables swap per theme, components never use `dark:` color utilities. Also set `color-scheme: light` and `color-scheme: dark` per theme so native controls and scrollbars follow.

Theme switching: the selector cycles system → light → dark → system. The icon is a monitor, sun or moon, and the label is localized ("Sistema/Claro/Oscuro", "System/Light/Dark"). The choice is stored in `localStorage['gramo-tema']` (`light` | `dark`; system = attribute removed). A blocking inline script in `index.html` applies `data-theme` before first paint, so the page never flashes the wrong theme.

### Named Rules
**The One Job Rule.** Each color has one job, the same on every screen. Cobalt frames and acts; locoto means short or losing; yolk means happening now; green means ready or approved. Never use locoto for a decorative accent or green for a brand moment.

**The Food Stays On The Plate Rule.** Food tints appear only inside plate shapes (mini plate, platito). They identify a product or ingredient and never color text, buttons or panels.

**The Text-Safe Split Rule.** Text never uses a fill token directly. Use its `-texto` partner (or `sobre-relleno` / `sobre-yema` on a fill). This split is what keeps dark mode legible.

**The No Raw Color Rule.** Components reference tokens only. No hex values in component code. The single exception is the platito inner arcs, which read food tokens by ingredient.

## Typography

**Display Font:** Baloo 2 (with "Arial Rounded MT Bold", system-ui), loaded at weights 400-800.
**Body Font:** Nunito (with system-ui, -apple-system, "Segoe UI"), loaded at weights 400-800.

**Character:** Baloo 2 is wide and rounded like a painted enamel sign. It gives figures and titles weight without shouting. Nunito is a friendly, neutral grotesque that stays readable at 12-17px on a phone or a kitchen tablet.

### Hierarchy
- **Display** (Baloo 2 700, 34px, line-height 1, -0.03em, tabular): the largest app figure, the forecast quantity ("4,22 kg"). On a waiter phone, the order total uses 26px.
- **Headline** (Baloo 2 700, 22px, line-height 1, -0.02em): station titles ("Cocina") and ticket numbers ("101"). The phone screen title ("Pedido 101") uses 19px, and price options use 20px.
- **Title** (Baloo 2 700, 15px, line-height 1.2, -0.01em): panel headings ("Margen por plato"), with a Nunito 600 12.5px `tinta-2` qualifier after them.
- **Figure** (Baloo 2 600-700, 15-18px, line-height 1, -0.02em, tabular): margins ("55,3 %"), stepper counts, stock quantities, ticket quantities inside the mini plate (18px), clocks and notice times (16px).
- **Body** (Nunito 400, 14-14.5px, line-height 1.45-1.55): explanations, notices, row text. Keep AI explanations within the panel width.
- **Body strong** (Nunito 700, 14px, line-height 1.25): product and ingredient names in rows.
- **Station line** (Nunito 700, 17px): ticket lines on the kitchen display, sized to read from the griddle.
- **Label** (Nunito 700, 15px): buttons. Toggles and small buttons use 13-13.5px.
- **Caption** (Nunito 600, 12.5-13.5px, `tinta-2`): prices under names, ticket metadata ("Mesa 3 · hace 1 min"), units, qualifiers.
- **Chip** (Nunito 700, 12-12.5px): status chips. Count badges use Nunito 800 11px. The solid "BAJO MÍNIMO" chip is the only uppercase text (Nunito 800 11px, +0.02em).

### Named Rules
**The Sign Letter Rule.** Baloo 2 is for titles and figures only: screen titles, panel titles, ticket numbers, prices, margins, quantities, totals. Never for body text, buttons, chips or labels.

**The Unit Whisper Rule.** A figure in Baloo 2 carries its unit in Nunito 700 at about half the size, with a small gap ("28,00 Bs", "4,22 kg", "440 / 1 500 g"). The unit is never set in Baloo 2.

**The Tabular Rule.** Every number uses tabular numerals (`font-variant-numeric: tabular-nums`) so columns of prices, grams and margins line up and do not jump when they update live.

## Layout

The app has three density modes, one per role, all on the enamel ground.

- **Waiter phone (≤ 430px wide).** Three stacked zones: a raised header (title + table chip, then the Mesa / Para llevar segmented control), a scrolling list of order items (8px gap, 10-12px side padding), and a raised footer pinned to the bottom (route chips "6 a cocina · 4 a barra", total row, full-width primary button). The total is always visible.
- **Kitchen and bar display (tablet or laptop).** A raised header (station title, filter pills, clock), then a row of equal ticket columns (`repeat(3, 1fr)`, 14px gap, 16px padding). Tickets put the action button at the bottom (`margin-top: auto`). The bar view is a single list of rows (16px radius, 10-12px padding).
- **Admin laptop (≥ 1024px).** A 60px cobalt top bar with tabs, then a body with 18-22px padding and 14px gaps. On the cost screen: a full-width live notice, then two panels (`1.25fr 1fr`, margins | stock). On the recommendation screen: two panels (`1.1fr 1fr`, decision | price options).

Spacing rhythm is 4-6-8-10-12-14-16-18-22px. Use 8-10px inside rows, 12-16px inside cards, and 14px between panels. Rows inside panels are separated by 1px `linea` dividers, not by gaps or boxes. Touch targets on the phone and the station displays must be at least 44px (product commitment). Primary and decision buttons are 48-50px tall.

Respect safe-area insets on the phone (`env(safe-area-inset-*)`), and pad side gutters to at least 16px.

## Elevation & Depth

Gramo is mostly flat, like enamel. Depth comes from tone: `blanco` surfaces on the `esmalte` ground, `esmalte` tiles inside `blanco` panels, and `esmalte-2` tracks. Selection and emphasis use **inset rings**, not shadows. Real shadows appear in only two places, both small and navy-tinted.

### Shadow Vocabulary
- **Ticket lift** (`box-shadow: 0 1px 2px rgba(19,35,63,.08), 0 12px 24px -18px rgba(19,35,63,.35)`): kitchen tickets only, so each order reads as a separate plate on the counter.
- **Segment knob** (`box-shadow: 0 1px 3px rgba(19,35,63,.14)`): the "on" segment of a segmented control.

### Ring Vocabulary (inset box-shadow)
- **Plate rim** (4px `cobalto`, inset): every mini plate (44px). On the cobalt shell, the logo uses a 4px white rim.
- **Selected** (2px `cobalto`, inset): an order item with quantity > 0.
- **Live** (2px `yema`, inset): the live notice.
- **Suggested** (2px `verde`, inset): the suggested price option.
- **Quiet border** (1.5px `linea`, inset): secondary button; toggles use a real 1.5px border.
- **Reject border** (1.5px `locoto-borde`, inset): reject button.

### Named Rules
**The Enamel Is Flat Rule.** Surfaces are flat at rest. Use a tone step or an inset ring before you reach for a shadow. Only tickets and the segment knob cast one.

## Shapes

The form language is pressed enamel: no sharp corners, and nothing heavier than a soft rim.

- **Pills** (999px): every button, chip, badge, toggle, filter, route chip, delta and stock rail.
- **Plates** (50%): mini plates, the platito, the logo, quantity discs on tickets, the stepper buttons (38px in the build; see Do's and Don'ts).
- **Window** (22px): kitchen tickets and the admin window.
- **Panel** (20px): admin panels.
- **Card** (18px): order items, live notice, forecast tiles, price options.
- **Row** (16px): bar rows. **Segment** (14px track, 11px knob). **Notice** (12px): the container notice inside a ticket.
- The active-tab indicator is a 4px yolk bar with a 4px 4px 0 0 radius, inset 12px from the tab edges.

## Components

### Buttons
Tactile, full pills; every button is at least 48px tall and set in Nunito 700 15px.
- **Shape:** fully round (999px), height 50px (ticket actions 48px), padding 0 20px, 8px gap before an optional 20px icon.
- **Primary:** `cobalto` fill, `sobre-relleno` text. Full width in the phone footer ("Enviar pedido"); "Empezar" on a pending ticket.
- **Approve / Ready:** `verde` fill, `sobre-relleno` text, check icon ("Aprobar", "Marcar listo").
- **Secondary:** `blanco` fill, `tinta` text, 1.5px `linea` inset ring, pen icon ("Editar").
- **Reject:** `blanco` fill, `locoto-texto` text, 1.5px `locoto-borde` inset ring, x icon ("Rechazar").
- **Quiet:** `esmalte-2` fill, `tinta` text ("Entregado").
- **Inverse:** `tinta` fill, `esmalte` text, small (13px, padding 10px 16px). Only for the action inside the live notice ("Ver recetas").
- **Hover / Focus:** background-color transition 0.2s; cobalt fills go to `cobalto-osc`. Focus is a 3px `cobalto` outline with a 3px offset (see Don'ts on dark contrast).
- **Decision row:** Approve, Edit and Reject sit together in one row with equal widths (`flex: 1`), always in that order.

### Chips
- **Style:** pill, Nunito 700 12px (ticket status 12.5px), padding 7px 10px, wash background + text-safe text. No border, except the synthetic chip.
- **Ticket status:** Pendiente = `cobalto-cl` / `cobalto-texto`; En preparación = `yema-cl` / `yema-texto`; Listo = `verde-cl` / `verde-texto`.
- **Recommendation status:** Propuesta = `cobalto-cl` / `cobalto-texto`; Aprobada = `verde-cl` / `verde-texto`; Editada = `yema-cl` / `yema-texto`; Rechazada = `locoto-cl` / `locoto-texto`.
- **Synthetic:** `esmalte-2` / `tinta-2` with a 1.5px dashed `trazo-sintetico` border ("Ejemplo sintético"). It sits next to every forecast or recommendation built on synthetic data.
- **Below minimum:** solid `locoto` / `sobre-relleno`, Nunito 800 11px uppercase, padding 4px 7px, inline after the ingredient name.
- **Table chip:** `cobalto-cl` / `cobalto-texto`, Nunito 700 13px, padding 8px 11px ("Mesa 3").
- **Route chip:** `esmalte-2`, Nunito 700 12px, padding 7px 9px, 14px icon ("6 a cocina", "4 a barra").
- **Delta:** margin change in points, Nunito 800 12.5px, minimum width 46px. Negative = `locoto-cl` / `locoto-texto`; zero = `esmalte-2` / `tinta-2`.

### Cards / Containers
- **Panel (admin):** `blanco`, 20px radius, padding 16px 18px, 10px internal gap. The heading is a Title with a caption qualifier aligned to the right baseline. No shadow.
- **Ticket (kitchen):** `blanco`, 22px radius, padding 16px, 12px gap, ticket lift shadow. Header: number (Headline) + status chip. Then a meta line (13.5px `tinta-2`, 16px icon), lines separated by 1px `linea`, an optional container notice, and the action pinned at the bottom.
- **Ticket line:** a 44px quantity disc (`esmalte` fill, 4px cobalt rim, Baloo 2 18px count) + item name in Nunito 700 17px.
- **Container notice:** `yema-cl` / `yema-texto`, Nunito 700 13px, 12px radius, box icon ("8 envases").
- **Bar row:** `blanco`, 16px radius, padding 10px 12px; "101 · item" on the left, count ("×4") in Baloo 2 15px on the right.
- **Live notice:** `blanco`, 18px radius, padding 12px 16px, 2px yolk inset ring. Time (Baloo 2 16px), then a sentence with tabular figures, then the inverse button pushed right.

### Inputs / Fields
- **Segmented control:** `esmalte-2` track, 14px radius, 4px padding, two equal segments at least 44px tall (the build's are about 35px). The "on" segment is `blanco` + segment knob shadow + `tinta` text; "off" is `tinta-2`. Labels are Nunito 700 13.5px ("Mesa" / "Para llevar").
- **Stepper:** 44px circular buttons (the build draws 38px, under the touch floor; `esmalte-2` "−", `cobalto` "+" with white icon) around the count in Baloo 2 17px (minimum width 24px). Items with no quantity show only "+".
- **Station filter:** pills, padding 9px 14px, Nunito 700 14px; active = `cobalto` / `sobre-relleno`, inactive = `esmalte-2` / `tinta-2`, the count included in the label ("Activos 3").
- **Theme and language toggles:** pills at least 44px tall (the showcase header uses 40px, under the touch floor), 1.5px `linea` border on `blanco`, Nunito 700 13.5px, 17px icon + label. Hover = `cobalto-cl` with a `cobalto` border. The language toggle shows the *target* code ("EN" while in Spanish) and its aria-label is in the target language ("Switch to English" / "Cambiar a español").
- No free-text input field exists in the build. Price edits in the recommendation flow must follow the secondary button language (`blanco`, 1.5px `linea` ring, pill or 18px radius, cobalt focus) until a field is designed and recorded.

### Navigation
- **Admin shell:** 60px `cobalto` bar, padding 0 22px, 18px gap. Logo: 30px cobalt disc with a white 4px rim and a 10px yolk dot, then "Gramo" in Baloo 2 700 18px white.
- **Tabs:** full-height links, Nunito 600 14px, padding 0 14px. Inactive = `sobre-cobalto-2`; active = `sobre-relleno` with the 4px yolk indicator at the bottom. Tabs: Resumen, Pedidos, Costos, Inventario, Compras, Kardex.
- **Count badge:** yolk pill, Nunito 800 11px, `sobre-yema` text, padding 4px 7px. It shows open alerts or recommendations ("Inventario 2", "Compras 2").
- **User line:** right-aligned, 13px `sobre-cobalto-2` ("El Valle · sáb 28 nov").
- **Phone and station screens** have no tab bar. Each shows only its own role (waiter, kitchen, bar), with a raised `blanco` header and a 1px `linea` bottom border.

### Order Item (waiter)
A `blanco` row with an 18px radius, padding 8px 10px, and a `44px 1fr auto` grid: mini plate, then name (Body strong) + price caption ("28,00 Bs", "10,00 Bs · 400 ml"), then the stepper. Selected (quantity > 0) = 2px cobalt inset ring. The mini plate is a 44px `blanco` circle with a 4px cobalt rim and a food-tint disc inset 9px. It identifies the product without reading: Clásico `pan`, Especial `yema`, Trancapecho `papa`, Soda `cebolla`.

### Platito (signature: cost as a plate)
An SVG plate, 54×54, rotated −90° so arcs start at 12 o'clock.
- **Outer rim** (r = 24, stroke 5): track in `cobalto-cl`, and a `cobalto` arc whose length = margin ÷ price × circumference. When costs rise, the rim gets thinner. That is the story.
- **Inner arcs** (r = 14, stroke 10): one arc per cost component, in that ingredient's food tint, with length proportional to its share of the cost. Order: beef (`pan`), potato (`papa`), rice (`arroz`), egg (`yema`), sarza (`tomate`).
- **Where:** admin margin rows (`54px 1fr auto auto`: platito, name + "28,00 · costo 11,40 → 12,52", margin figure in Baloo 2 17px, delta chip) and price options in the recommendation.
- **Accessibility:** the SVG has a localized `<title>` ("Margen 55,3 %" / "Margin 55.3%"). The platito is never the only carrier: the margin figure is always printed beside it.

### Stock Rail
A 12px pill track in `esmalte-2`. The fill width = stock ÷ scale, in `cobalto` (or `locoto` when below minimum). A 2px `tinta` marker sits at the minimum. Above the rail: ingredient name (Body strong, plus the below-minimum chip if needed) and quantity in Baloo 2 15px with the scale in a caption ("440 / 1 500 g"). The remaining ingredients sit below in a 3-column summary grid (caption label + Baloo 2 14px value) above a `linea` divider.

### Recommendation Decision
- **Header:** Title ("Comprar carne de res") + Propuesta chip + Ejemplo sintético chip.
- **Versus tiles** (two equal columns, 10px gap, 18px radius, padding 14px): the traditional rule tile in `esmalte`, and the Gramo tile in a `cobalto` fill with `sobre-relleno` text and a `sobre-cobalto-2` caption. Each tile shows the method caption, the quantity (Display + unit), the cost, and one consequence line. Risk = `locoto-texto` 700; on cobalt, the positive line = white 700.
- **Explanation:** Body 14.5px with the key figures in bold, then a caption stating that Gramo computed the figures and the text only explains them, and that the forecast is synthetic when it is.
- **Price options:** `esmalte` tiles, 18px radius, `54px 1fr auto` grid, with a platito, price (Baloo 2 20px) and margin caption. The suggested option = `blanco` + 2px `verde` inset ring + `verde-cl`/`verde-texto` tag ("Recupera el margen").
- **Actions:** the decision row (Aprobar, Editar, Rechazar) pinned to the bottom of the panel.

### Icons
Inline stroke SVG, 20px (16px in ticket meta, 14px in route chips, 17px in toggles), stroke 2, round caps and joins, `currentColor`. The build's symbols are Lucide shapes (plus, minus, check, x, pen, bag, flame, cup, box, clock, book, sun, moon, monitor, languages, scale), so `lucide-react` is the matching set.

### Presentation only (not app components)
These exist only in the scroll showcase. Never ship them in the app:
- Device frames: the cobalt phone bezel (330×690, 50px radius), the dark tablet and bar frames (`#1d2738`), the laptop window shadow, and their scroll-driven 3D rotation (`--p`, `--q`).
- The hero: the exploded top-down SVG silpancho (seeded random rice, potatoes, beef, egg, sarza) that turns and splits into layers with gram labels, and the hero price/cost/margin trio.
- Sticky scene layout, scene copy blocks with icon bullets, the system swatch grid, the showcase header with links to the other proposals, the footer, and the "swipe sideways" pan hint for scaled screens on small phones.

The theme and language toggles in the showcase header **are** app requirements (see Inputs).

## Do's and Don'ts

### Do:
- **Do** use cobalt for the shell, navigation, primary action and margin, and nothing else.
- **Do** keep locoto for below-minimum and loss, yolk for happening now (active tab, badges, live notice), and green for ready and approved.
- **Do** show ticket status with the three chips: Pendiente (`cobalto-cl`), En preparación (`yema-cl`), Listo (`verde-cl`). Show recommendation status with Propuesta, Aprobada, Editada and Rechazada.
- **Do** draw cost as a platito wherever a margin is compared (admin margin rows, price options). Derive the inner arcs from the recipe's real cost lines, and print the margin figure beside it.
- **Do** pair every fill with its text-safe token (`-texto`, `sobre-relleno`, `sobre-yema`). Check both themes.
- **Do** set titles and figures in Baloo 2 and everything else in Nunito, with tabular numerals and Nunito units.
- **Do** keep touch targets at 44px or more on the phone and the station screens, and buttons at 48-50px.
- **Do** mark every synthetic figure with the dashed "Ejemplo sintético" chip.
- **Do** put every user-facing string in the i18next files (`es` and `en`), including aria-labels, SVG titles, chips and relative times ("hace 1 min" / "1 min ago"). No string literal in a component.
- **Do** format numbers per locale with one shared helper fed by Decimal values (HALF_UP at presentation only). Spanish: comma decimals and a space for thousands ("1 500,50", "55,3 %"). English: "1,500.50", "55.3%". Use a non-breaking space for the Spanish thousands group and before "%", "Bs", "g" and "kg". Do not rely on `Intl.NumberFormat('es-BO')` alone: it outputs "1.500,50". Units (g, ml, kg, u, Bs) stay the same in both languages.
- **Do** keep menu item names untranslated in English (Silpancho Clásico, Silpancho Especial, Trancapecho, Jugo de Naranja, Soda personal). Translate ingredient names, units of meaning, chips and UI text ("Carne de res" → "Beef").
- **Do** request the LLM explanation in the selected language, and re-request it when the language changes. The figures inside it come from deterministic code, formatted with the locale helper.
- **Do** store the language in `localStorage['gramo-idioma']` (`es` | `en`), update `<html lang>`, and default to Spanish.
- **Do** store the theme in `localStorage['gramo-tema']` and apply `data-theme` with an inline script before first paint. With no stored choice, follow `prefers-color-scheme`.
- **Do** respect `prefers-reduced-motion`. App motion is limited to 0.2s color transitions.

### Don't:
- **Don't** use food tints outside a plate shape, or as text, button or panel colors.
- **Don't** write a hex value in a component, or use a fill token as a text color.
- **Don't** use `dark:` color utilities. Tokens swap through custom properties.
- **Don't** set body text, buttons or chips in Baloo 2.
- **Don't** add shadows beyond the ticket lift and the segment knob. Use tone steps and inset rings.
- **Don't** use sharp corners. Everything is a pill, a circle or a 11-22px enamel radius.
- **Don't** ship showcase material (device frames, exploded silpancho, scroll rotation) as app UI.
- **Don't** let the platito stand alone. It always comes with its printed margin figure and localized title.
- **Don't** let a focus ring fall under 3:1 against its surface. The build's 3px `cobalto` ring measures 2.65:1 on the dark ground. This is an open defect, not a rule. The fix must keep the ring visible in dark mode.
- **Don't** let the LLM produce or alter any figure shown in the UI. It only explains numbers computed by code.
