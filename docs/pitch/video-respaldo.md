# Video de respaldo de la demo (3 minutos)

Se graba antes de subir al estrado. Si falla la red, la laptop o la IA, se proyecta este video y se narra en vivo encima.

## Preparación
- Estado inicial oficial: `make demo-reset` (o `make deploy-seed` en la laptop). Ollama y la laptop cargados con la batería al 100 % y cargador conectado.
- Dos dispositivos visibles: el celular del mesero y la pantalla de cocina/admin en la laptop. Tema claro, brillo al máximo, notificaciones apagadas.
- Herramientas: `wf-recorder` o OBS (pantalla de la laptop), grabación de pantalla nativa del celular (mesero), `ffmpeg` para unir y comprimir (`ffmpeg -i entrada.mkv -vcodec libx264 -crf 28 -preset veryfast respaldo.mp4`). 1080p, 30 fps, sin audio del sistema; la voz se graba aparte o en vivo.

## Guion en orden (180 s)
1. 0:00 a 0:20. Problema: la silpanchería y sus tres números que hoy no se conocen (costo real, stock, margen). Pantalla de admin con costos.
2. 0:20 a 0:50. Mesero toma un pedido en el celular. Se ve el comando enviado.
3. 0:50 a 1:20. Cocina y barra reciben su comanda en vivo (SSE). Cambiar estado a "listo".
4. 1:20 a 1:50. Inventario al gramo: el stock bajó solo; el escenario oficial de 3 pedidos simultáneos da el mismo resultado que en serie.
5. 1:50 a 2:20. Cambio de precio de un insumo: costos y márgenes se recalculan al instante.
6. 2:20 a 2:50. Recomendación de IA con explicación; el administrador aprueba. Mostrar la etiqueta de origen (LLM o plantilla).
7. 2:50 a 3:00. Cierre: todo corre en esta laptop, sin internet, costo USD 0. Mostrar el Wi-Fi apagado con la app funcionando.

## Tomas extra (por si el video se corta)
- Capturas de pantalla de cada paso en `docs/pitch/capturas/` (PNG).
- Toma del Wi-Fi apagado y la app respondiendo (prueba del bono offline).

## Dónde guardarlo
- Archivo `respaldo.mp4` (< 100 MB) en un pendrive y en el celular de cada integrante, más una copia en Drive del equipo. No va al repositorio (archivos pesados); aquí solo queda este guion.
- Reproducible sin internet: abrirlo desde el pendrive con `mpv respaldo.mp4`.
- Probar el pendrive en la laptop de proyección antes de la presentación.
