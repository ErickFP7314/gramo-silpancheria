# F00 (mitad web): esqueleto de `apps/web`

## Qué se construyó
- Vite + React 19 + TypeScript, Tailwind v4 (`@tailwindcss/vite`), TanStack Query, React Router, i18next, lucide-react.
- Rutas `/` (inicio con 4 enlaces), `/mesero` (móvil: cabecera, Mesa/Para llevar, pie fijo con total), `/cocina` y `/barra` (cabecera de estación), `/admin` (barra cobalto de 60 px con pestañas). Cada una con mensaje de estado vacío.
- Tokens de `DESIGN.md` en `src/styles/tokens.css` (claro, oscuro y sistema) y mapeo a Tailwind en `src/styles/index.css` (`bg-esmalte`, `text-acento-texto`, ...). Los componentes no usan hex.
- Cliente de API tipado en `src/api/client.ts` (lee `VITE_API_URL`, por defecto `http://localhost:8000`; montos como string). Aún no está conectado a pantallas.
- PWA con `vite-plugin-pwa`: manifest (Gramo, tema `#1c4fa3`), íconos PNG de un plato con aro cobalto (`public/`, regenerables con `scripts/make-icons.ts`). `base: './'` para envolverla luego con Capacitor (APK).

## Cómo correrlo
```
cd apps/web
npm install
npm run dev          # http://localhost:5173
npm run lint && npm run typecheck && npm run build
npx playwright install chromium   # una vez
npx playwright test               # levanta build + preview en :4173; proyectos mobile y desktop
node --experimental-strip-types scripts/capturas.ts   # con el preview activo; guarda en docs-capturas/
```
Variable opcional: `VITE_API_URL` (en `.env`, ignorado por git).

## Tema e idioma
- Tema: botón que cicla sistema, claro, oscuro. Guarda en `localStorage['gramo-tema']` (sistema = se borra la clave y se quita `data-theme`). Un script en `index.html` lo aplica antes de pintar. Todo cambia con variables CSS, sin clases `dark:`.
- Idioma: botón ES/EN (muestra el idioma destino). Guarda en `localStorage['gramo-idioma']`, actualiza `<html lang>`. Textos en `src/locales/es.json` y `en.json`; ningún texto en los componentes.
- Números: `src/lib/format.ts`. es: `1 500,50` con espacio fino sin salto; en: `1,500.50`. Redondeo HALF_UP sobre el string decimal (sin `number`).
- Los nombres del menú son datos y no se traducen (aún no hay menú cargado).

## Detalles a saber
- El botón de idioma tiene su etiqueta accesible en el idioma destino por diseño ("Cambiar a español" en EN); la prueba F13 la excluye.
- Se usa `BrowserRouter` (rutas limpias). Si Capacitor diera problemas con rutas directas, cambiar a `HashRouter` en `src/App.tsx`.
- No se pudo crear `apps/web/.env.example` (permiso denegado en el entorno): crear a mano con `VITE_API_URL=http://localhost:8000`.
- Las fuentes vienen de Google Fonts: sin red se usa la pila de respaldo.

## Pendiente / siguiente paso
- El Makefile (`make dev`, `make check`) lo hace el otro agente; deberá llamar a `npm --prefix apps/web run lint|typecheck|build` y a `npx playwright test`.
- F03 (pedido real), F05 (comandas SSE), F06 (admin) llenan los estados vacíos.

## Cómo explicarlo al jurado
- "Un solo sistema visual, Peltre: esmalte de mercado cochabambino, aro cobalto, colores de comida solo en el plato."
- "Claro y oscuro con las mismas variables; el oscuro es peltre azul marino, no un gris invertido, y cumple contraste AA."
- "Interfaz completa en español e inglés con un selector; ni un texto escrito dentro de los componentes, y las cifras cambian de formato según el idioma."
- "Es una PWA instalable: la misma app web se empaquetará como APK para el celular del mesero."
- "Botones de al menos 44 px, foco visible y respeto a reducir movimiento: pensado para manos ocupadas en la cocina."
