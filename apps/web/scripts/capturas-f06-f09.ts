// Capturas de /admin (Resumen) y Compras e IA (escritorio) tras el escenario oficial, claro y oscuro.
// Requiere un preview con VITE_API_MOCK=1:  BASE_URL=http://localhost:4392 node --experimental-strip-types scripts/capturas-f06-f09.ts
import { chromium } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const base = process.env.BASE_URL ?? 'http://localhost:4173'
const salida = (n: string) => fileURLToPath(new URL(`../docs-capturas/${n}`, import.meta.url))
const navegador = await chromium.launch()

for (const tema of ['light', 'dark'] as const) {
  const ctx = await navegador.newContext({ viewport: { width: 1280, height: 900 }, colorScheme: tema })
  const admin = await ctx.newPage()
  await admin.goto(`${base}/admin?pestana=costos`)
  await admin.getByTestId('precio-valor').fill('56.00')
  await admin.getByTestId('precio-enviar').click()
  await admin.getByTestId('precio-ok').waitFor()

  const mesero = await ctx.newPage()
  const pedido = async (modo: 'mesa' | 'llevar', mesa: number, items: [string, number][]) => {
    await mesero.goto(`${base}/mesero`)
    if (modo === 'llevar') await mesero.getByRole('button', { name: /^(Para llevar|Takeaway)$/ }).click()
    else for (let i = 1; i < mesa; i++) await mesero.getByRole('button', { name: /^(Mesa siguiente|Next table)$/ }).click()
    for (const [id, n] of items) for (let i = 0; i < n; i++) await mesero.getByTestId(`producto-${id}`).getByRole('button').last().click()
    await mesero.getByTestId('enviar-pedido').click()
    await mesero.getByTestId('pedido-exito').waitFor()
  }
  await pedido('mesa', 3, [['PROD-01', 6], ['PROD-04', 4]])
  await pedido('llevar', 0, [['PROD-01', 4], ['PROD-03', 4], ['PROD-05', 2]])
  await pedido('mesa', 1, [['PROD-03', 2], ['PROD-04', 2], ['PROD-05', 2]])

  await admin.goto(`${base}/admin`)
  await admin.getByTestId('alerta-INS-01').waitFor()
  await admin.evaluate((t) => document.documentElement.setAttribute('data-theme', t), tema)
  await admin.waitForTimeout(500)
  await admin.screenshot({ path: salida(`admin-resumen-${tema}.png`), fullPage: true })

  await admin.goto(`${base}/admin?pestana=compras`)
  await admin.getByTestId('recomendacion-1').waitFor()
  await admin.evaluate((t) => document.documentElement.setAttribute('data-theme', t), tema)
  await admin.waitForTimeout(500)
  await admin.screenshot({ path: salida(`admin-compras-${tema}.png`), fullPage: true })
  await ctx.close()
}
await navegador.close()
