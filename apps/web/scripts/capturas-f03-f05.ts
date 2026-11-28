// Capturas de /mesero (móvil) y /cocina (escritorio) con pedidos del escenario, claro y oscuro.
// Requiere un preview con VITE_API_MOCK=1 en :4173:  node --experimental-strip-types scripts/capturas-f03-f05.ts
import { chromium, devices } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const base = process.env.BASE_URL ?? 'http://localhost:4173'
const salida = (n: string) => fileURLToPath(new URL(`../docs-capturas/${n}`, import.meta.url))
const navegador = await chromium.launch()

for (const tema of ['light', 'dark'] as const) {
  // Un contexto por tema: comparten el mismo localStorage entre páginas.
  const movil = await navegador.newContext({ ...devices['Pixel 7'], colorScheme: tema })
  const mesero = await movil.newPage()
  await mesero.goto(`${base}/mesero`)
  const tocar = async (id: string, n: number) => {
    for (let i = 0; i < n; i++) await mesero.getByTestId(`producto-${id}`).getByRole('button').last().click()
  }
  await tocar('PROD-01', 6)
  await tocar('PROD-04', 4)
  await mesero.getByTestId('enviar-pedido').click()
  await mesero.getByTestId('pedido-exito').waitFor()
  await mesero.getByRole('button', { name: /^(Para llevar|Takeaway)$/ }).click()
  await tocar('PROD-01', 4)
  await tocar('PROD-03', 4)
  await tocar('PROD-05', 2)
  await mesero.evaluate((t) => document.documentElement.setAttribute('data-theme', t), tema)
  await mesero.waitForTimeout(400)
  await mesero.screenshot({ path: salida(`mesero-pedido-${tema}.png`) })
  await mesero.getByTestId('enviar-pedido').click()
  await mesero.waitForTimeout(500)

  const escritorio = await navegador.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: tema })
  await escritorio.addInitScript(([k, v]) => localStorage.setItem(k, v), ['gramo-mock-db', await mesero.evaluate(() => localStorage.getItem('gramo-mock-db') ?? '')])
  const cocina = await escritorio.newPage()
  await cocina.goto(`${base}/cocina`)
  await cocina.getByTestId(/^comanda-/).first().waitFor()
  await cocina.getByTestId('accion-3').click() // el pedido para llevar pasa a En preparación
  await cocina.evaluate((t) => document.documentElement.setAttribute('data-theme', t), tema)
  await cocina.waitForTimeout(500)
  await cocina.screenshot({ path: salida(`cocina-comandas-${tema}.png`) })
  await escritorio.close()
  await movil.close()
}
await navegador.close()
