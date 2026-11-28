import { expect, test } from '@playwright/test'

const fondo = (page: import('@playwright/test').Page) =>
  page.evaluate(() => getComputedStyle(document.body).backgroundColor)

test('F20: el selector pasa sistema -> claro -> oscuro y cambia el fondo', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'light' })
  await page.goto('/admin')
  const html = page.locator('html')
  await expect(html).not.toHaveAttribute('data-theme', /.*/)
  const toggle = page.getByTestId('tema-toggle')
  await toggle.click() // claro
  await expect(html).toHaveAttribute('data-theme', 'light')
  const claro = await fondo(page)
  await toggle.click() // oscuro
  await expect(html).toHaveAttribute('data-theme', 'dark')
  expect(claro).not.toBe('rgb(20, 17, 23)')
  await expect.poll(() => fondo(page)).toBe('rgb(20, 17, 23)') // --esmalte oscuro #141117 (tras la transición de 0,2 s)
})

test('F20: la elección se recuerda al recargar, sin parpadeo', async ({ page }) => {
  await page.goto('/mesero')
  const toggle = page.getByTestId('tema-toggle')
  await toggle.click()
  await toggle.click()
  await page.reload()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
  expect(await page.evaluate(() => localStorage.getItem('gramo-tema'))).toBe('dark')
})

test('F20: sin elección sigue al sistema', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' })
  await page.goto('/cocina')
  expect(await fondo(page)).toBe('rgb(20, 17, 23)')
})
