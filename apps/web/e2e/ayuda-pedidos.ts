import { expect, type Page } from '@playwright/test'

/** Agrega `n` unidades de un producto del menú oficial (el botón «+» es el último de la fila). */
export async function agregar(page: Page, productoId: string, n: number): Promise<void> {
  const fila = page.getByTestId(`producto-${productoId}`)
  for (let i = 0; i < n; i++) await fila.getByRole('button').last().click()
  await expect(page.getByTestId(`cantidad-${productoId}`)).toHaveText(String(n))
}

/** Pedido #101 del escenario oficial: Mesa 3, 6 Silpancho Clásico y 4 Jugo = 208,00 Bs. */
export async function pedido101(page: Page): Promise<void> {
  await page.goto('/mesero')
  for (let i = 0; i < 2; i++) await page.getByRole('button', { name: /^(Mesa siguiente|Next table)$/ }).click()
  await expect(page.getByTestId('mesa-numero')).toHaveText('3')
  await agregar(page, 'PROD-01', 6)
  await agregar(page, 'PROD-04', 4)
}

/** Pedido #102: para llevar, 4 Clásico + 4 Trancapecho + 2 Soda = 216,00 Bs y 8 envases. */
export async function pedido102(page: Page): Promise<void> {
  await page.goto('/mesero')
  await page.getByRole('button', { name: /^(Para llevar|Takeaway)$/ }).click()
  await agregar(page, 'PROD-01', 4)
  await agregar(page, 'PROD-03', 4)
  await agregar(page, 'PROD-05', 2)
}

export async function enviar(page: Page): Promise<void> {
  await page.getByTestId('enviar-pedido').click()
  await expect(page.getByTestId('pedido-exito')).toBeVisible()
}
