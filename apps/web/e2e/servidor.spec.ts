import { expect, test } from '@playwright/test'

test('Servidor: guarda la URL y «Probar conexión» falla contra una URL inalcanzable', async ({ page }) => {
  await page.route('http://127.0.0.1:1/**', (r) => r.abort('connectionrefused'))
  await page.goto('/mesero')
  await page.getByTestId('ajustes-abrir').click()
  const url = page.getByTestId('ajustes-url')
  await url.fill('http://127.0.0.1:1/')
  await page.getByTestId('ajustes-probar').click()
  await expect(page.getByTestId('ajustes-resultado')).toHaveAttribute('data-estado', 'error')
  await page.getByTestId('ajustes-guardar').click()
  await page.waitForLoadState('load')
  expect(await page.evaluate(() => localStorage.getItem('gramo-api'))).toBe('http://127.0.0.1:1')
  await page.getByTestId('ajustes-abrir').click()
  await expect(page.getByTestId('ajustes-url')).toHaveValue('http://127.0.0.1:1')
})

test('Servidor: el error se muestra si la prueba falla (sin mock)', async ({ page }) => {
  await page.goto('/mesero')
  await page.getByTestId('ajustes-abrir').click()
  await page.getByTestId('ajustes-url').fill('http://127.0.0.1:1')
  await page.getByTestId('ajustes-probar').click()
  await expect(page.getByTestId('ajustes-resultado')).toHaveAttribute('data-estado', 'error')
})
