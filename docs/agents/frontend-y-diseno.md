# Frontend y diseño: diseño B «Peltre», tema oscuro e inglés

Léela antes de crear o tocar cualquier pantalla (`apps/web`). El sistema completo, con todos los tokens, está en `DESIGN.md`. La referencia visual viva es `docs/diseno/propuestas/b-peltre.html`: ábrela y prueba los botones EN/ES y Sistema/Claro/Oscuro.

## Lo que no se negocia
1. **Un solo mundo visual: B «Peltre».**
   - Paleta del logo de Gramo (28/11): fondo clara de huevo (#fffaf3); en oscuro, carbón (#141117).
   - Borde y botones en brasa naranja: el token se sigue llamando `cobalto` (no renombrar; ver la revisión al inicio de `DESIGN.md`).
   - Cada plato e insumo lleva su foto con `<Foto id="PROD-01" />` (`public/fotos/<id>.jpg`, créditos en `public/fotos/CREDITOS.md`). La foto acompaña al nombre, nunca lo reemplaza.
   - Colores de comida para identificar productos.
   - No mezclar nada de las propuestas A, C o D.
2. **Cada color sale de un token** (variables CSS expuestas en el tema de Tailwind).
   - Cada token tiene un valor claro y uno oscuro.
   - Prohibido escribir colores hex en componentes.
3. **El color se elige por su trabajo.** Los tokens de texto y los de relleno están separados; un relleno no se usa como color de letra, porque así es como el tema oscuro pasa el contraste.

   | Color | Trabajo |
   |---|---|
   | Cobalto | Marco, navegación, acción principal y margen |
   | Locoto | Bajo mínimo y pérdida |
   | Yema | Lo que pasa ahora: pestaña activa, aviso en vivo |
   | Verde | Listo y aprobado |
   | Colores de comida | Productos e insumos |

4. **Tema.**
   - Atributo `data-theme="light|dark"` en `<html>`; sin el atributo se sigue al sistema (`prefers-color-scheme`).
   - La elección se guarda en `localStorage` con la clave `gramo-tema`, dentro de `try/catch`.
   - Un script en el `<head>` aplica el tema antes de pintar, para que no parpadee.
5. **Idioma.**
   - i18next con `es` (por defecto) y `en`. Ningún texto escrito directo en JSX.
   - Números con el formateador propio de `DESIGN.md`: en español «1 500,50», con espacio fino para los miles. Ojo: `Intl.NumberFormat('es-BO')` da «1.500,50». En inglés, `Intl.NumberFormat('en')` da «1,500.50».
   - Los nombres del menú no se traducen.
   - La explicación del LLM se pide en el idioma activo.
   - El idioma se guarda en `gramo-idioma`.
6. **Tipografía.**
   - Baloo 2 solo para títulos y cifras grandes.
   - Nunito para todo lo demás, con `font-variant-numeric: tabular-nums` en montos, gramos y tablas.
7. **Accesibilidad.**
   - Contraste AA en claro y en oscuro.
   - Botones táctiles de al menos 44 px en el mesero.
   - Foco visible.
   - Los estados se distinguen por texto o forma además del color.
   - Respetar `prefers-reduced-motion`.

## El movimiento propio: el «platito»
El costo de cada producto se dibuja como un plato en SVG:
- **Arcos interiores:** la composición del costo, con el color de cada insumo.
- **Arco exterior cobalto:** el margen (`(precio − costo) / precio`). El borde se adelgaza cuando sube un insumo.

Se usa en las filas de margen del administrador y en las opciones de precio. El trazo se pinta con `style="stroke: var(--token)"` para que cambie con el tema.

## Lo que es solo de la página vitrina (no va a la app)
- Los marcos de celular, tablet y laptop.
- El silpancho que se separa en capas.
- Las animaciones de giro con el scroll.
- La galería de las cuatro propuestas.

## Estados y textos fijos
- **Comandas:** Pendiente (cobalto claro), En preparación (yema claro), Listo (verde claro).
- **Recomendación:** propuesta, aprobada, editada, rechazada.
- **Datos sintéticos:** chip «Ejemplo sintético» con borde punteado.

## Cómo se verifica
Prueba Playwright `e2e/f20-tema-oscuro.spec.ts`:
- cambia a oscuro y revisa que `data-theme="dark"` esté puesto;
- verifica que el fondo del body cambió;
- verifica que no aparecen textos en español al pasar a EN (`e2e/f13-ingles.spec.ts`), salvo los nombres del menú.

Además, una captura en claro y otra en oscuro de las cuatro pantallas va en `docs/pitch/`.
