import { expect, test } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const leer = (n: string): unknown => JSON.parse(readFileSync(fileURLToPath(new URL('../src/locales/' + n, import.meta.url)), 'utf8'))
const es = leer('es.json')
const en = leer('en.json')

// Textos de interfaz en español que no deben aparecer en inglés (se excluyen los que son
// iguales en ambos idiomas, p. ej. el nombre de la marca, y la etiqueta del propio selector,
// que por diseño se escribe en el idioma de destino).
function textosEs(obj: unknown, acc: string[] = []): string[] {
  if (typeof obj === 'string') acc.push(obj)
  else if (obj && typeof obj === 'object') Object.values(obj).forEach((v) => textosEs(v, acc))
  return acc
}
const PROPIOS_EN_AMBOS = ['Gramo', 'Silpanchería El Valle', 'Bs', 'EN', 'ES', 'Switch to English']
const INGLES = textosEs(en)
const ESPANOL = textosEs(es).filter((s) => !PROPIOS_EN_AMBOS.includes(s) && !INGLES.includes(s) && !s.includes('{{'))

for (const ruta of ['/', '/mesero', '/cocina', '/barra', '/admin']) {
  test(`F13: ${ruta} en inglés no deja textos en español`, async ({ page }) => {
    await page.goto(ruta)
    await page.getByTestId('idioma-toggle').click()
    await expect(page.locator('html')).toHaveAttribute('lang', 'en')
    const cuerpo = await page.locator('body').innerText()
    const etiquetas = await page.locator('[aria-label]').evaluateAll((els) =>
      els.map((e) => (e.getAttribute('aria-label') ?? '')).filter((a) => a !== 'Cambiar a español'),
    )
    const visible = [cuerpo, ...etiquetas].join('\n')
    for (const s of ESPANOL) expect(visible, `aparece "${s}"`).not.toContain(s)
    expect(await page.evaluate(() => localStorage.getItem('gramo-idioma'))).toBe('en')
  })
}

test('F13: el idioma se recuerda y vuelve a español', async ({ page }) => {
  await page.goto('/mesero')
  await page.getByTestId('idioma-toggle').click()
  await page.reload()
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Order')
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Pedido')
})

test('F13: el total usa el formato del idioma', async ({ page }) => {
  await page.goto('/mesero')
  await expect(page.getByText(/^0,00\sBs$/)).toBeVisible()
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByText(/^0\.00\sBs$/)).toBeVisible()
})
