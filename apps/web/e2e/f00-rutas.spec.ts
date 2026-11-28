import { expect, test } from '@playwright/test'

for (const ruta of ['/mesero', '/cocina', '/barra', '/admin']) {
  test(`F00: ${ruta} carga sin errores de consola`, async ({ page }) => {
    const errores: string[] = []
    page.on('console', (m) => {
      if (m.type() === 'error') errores.push(m.text())
    })
    page.on('pageerror', (e) => errores.push(e.message))
    await page.goto(ruta)
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    await expect(page.getByTestId('estado-vacio')).toBeVisible()
    // Las fuentes de Google pueden fallar sin red: no cuentan como error de la app.
    const propios = errores.filter((e) => !/fonts\.(googleapis|gstatic)|ERR_(INTERNET|NAME|CONNECTION|FAILED)/i.test(e))
    expect(propios).toEqual([])
  })
}

test('F00: inicio enlaza las cuatro pantallas', async ({ page }) => {
  await page.goto('/')
  for (const r of ['mesero', 'cocina', 'barra', 'admin']) {
    await expect(page.locator(`a[href="/${r}"]`)).toBeVisible()
  }
})

test('F00: objetivos táctiles de al menos 44 px', async ({ page }) => {
  await page.goto('/mesero')
  for (const b of await page.getByRole('button').all()) {
    const caja = await b.boundingBox()
    expect(caja!.height).toBeGreaterThanOrEqual(43.5)
    expect(caja!.width).toBeGreaterThanOrEqual(43.5)
  }
})
