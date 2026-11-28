// Capturas de las 4 rutas en claro/oscuro, móvil y escritorio (servidor de vista previa en :4173):
//   node --experimental-strip-types scripts/capturas.ts
import { chromium, devices } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const base = process.env.BASE_URL ?? 'http://localhost:4173'
const salida = (n: string) => fileURLToPath(new URL(`../docs-capturas/${n}`, import.meta.url))
const perfiles = {
  mobile: devices['Pixel 7'],
  desktop: { viewport: { width: 1280, height: 800 } },
}

const navegador = await chromium.launch()
for (const [nombre, perfil] of Object.entries(perfiles)) {
  for (const tema of ['light', 'dark'] as const) {
    const ctx = await navegador.newContext({ ...perfil, colorScheme: tema })
    const page = await ctx.newPage()
    for (const ruta of ['mesero', 'cocina', 'barra', 'admin']) {
      await page.goto(`${base}/${ruta}`)
      await page.evaluate((t) => document.documentElement.setAttribute('data-theme', t), tema)
      await page.waitForTimeout(400)
      await page.screenshot({ path: salida(`${ruta}-${nombre}-${tema}.png`) })
    }
    await ctx.close()
  }
}
await navegador.close()
