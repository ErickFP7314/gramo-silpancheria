import { expect, test } from '@playwright/test'
import { agregar, enviar, pedido101, pedido102 } from './ayuda-pedidos'

test('F03: pedido #101 (Mesa 3) suma 208,00 y se envía con su número y estado', async ({ page }) => {
  await pedido101(page)
  await expect(page.getByTestId('total')).toHaveText(/^208,00\sBs$/)
  await expect(page.getByTestId('envases')).toHaveCount(0) // en mesa no hay envases
  await page.getByTestId('enviar-pedido').click()
  await expect(page.getByTestId('enviar-pedido')).toBeDisabled() // cargando
  await expect(page.getByTestId('pedido-exito')).toBeVisible()
  const exito = page.getByTestId('pedido-exito')
  await expect(exito).toContainText('#101')
  await expect(exito.getByTestId('estado-chip')).toHaveAttribute('data-estado', 'pendiente')
  await expect(page.getByTestId('total')).toHaveText(/^0,00\sBs$/) // carrito vacío
  await expect(page.getByTestId('reciente-101')).toBeVisible()
  await expect(page.getByTestId('reciente-101').getByTestId('estado-chip')).toHaveAttribute('data-estado', 'pendiente')
})

test('F03: el total cambia de formato en inglés (208.00)', async ({ page }) => {
  await pedido101(page)
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByTestId('total')).toHaveText(/^208\.00\sBs$/)
})

test('F03: para llevar #102 suma 216,00 y muestra 8 envases (solo platos)', async ({ page }) => {
  await pedido102(page)
  await expect(page.getByTestId('total')).toHaveText(/^216,00\sBs$/)
  await expect(page.getByTestId('envases')).toContainText('8')
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByTestId('total')).toHaveText(/^216\.00\sBs$/)
  await expect(page.getByTestId('envases')).toHaveText('8 containers')
})

test('F03: sin productos no se puede enviar y los botones son táctiles (44 px)', async ({ page }) => {
  await page.goto('/mesero')
  await expect(page.getByTestId('enviar-pedido')).toBeDisabled()
  await agregar(page, 'PROD-05', 1)
  for (const b of await page.getByTestId('producto-PROD-05').getByRole('button').all()) {
    const caja = await b.boundingBox()
    expect(caja!.height).toBeGreaterThanOrEqual(43.5)
    expect(caja!.width).toBeGreaterThanOrEqual(43.5)
  }
  await expect(page.getByTestId('enviar-pedido')).toBeEnabled()
})

test('F03: si falla el envío muestra el error y reintentar no duplica el pedido', async ({ page }) => {
  await pedido101(page)
  await page.evaluate(() => localStorage.setItem('gramo-mock-fallo', 'pedido'))
  await page.getByTestId('enviar-pedido').click()
  await expect(page.getByTestId('error-envio')).toBeVisible()
  await expect(page.getByTestId('enviar-pedido')).toBeEnabled()
  await expect(page.getByTestId('total')).toHaveText(/^208,00\sBs$/) // el carrito se conserva
  await page.evaluate(() => localStorage.removeItem('gramo-mock-fallo'))
  await enviar(page)
  await expect(page.getByTestId('pedido-exito')).toContainText('#101')
  await expect(page.getByTestId('pedidos-recientes').getByRole('listitem')).toHaveCount(1)
})
