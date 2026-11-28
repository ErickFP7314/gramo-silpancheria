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

/** Pedido #103: Mesa 1, 2 Trancapecho + 2 Jugo + 2 Soda = 80,00 Bs. */
export async function pedido103(page: Page): Promise<void> {
  await page.goto('/mesero')
  await expect(page.getByTestId('mesa-numero')).toHaveText('1')
  await agregar(page, 'PROD-03', 2)
  await agregar(page, 'PROD-04', 2)
  await agregar(page, 'PROD-05', 2)
}

/** Los tres pedidos del escenario oficial, uno tras otro, desde la pantalla del mesero. */
export async function pedidosOficiales(page: Page): Promise<void> {
  await pedido101(page)
  await enviar(page)
  await pedido102(page)
  await enviar(page)
  await pedido103(page)
  await enviar(page)
}

export async function enviar(page: Page): Promise<void> {
  await page.getByTestId('enviar-pedido').click()
  await expect(page.getByTestId('pedido-exito')).toBeVisible()
}

/** Paso 1 del escenario oficial: el Frigorífico del Valle sube la carne de 48 a 56 Bs/kg (desde el formulario del admin). */
export async function subirCarne(page: Page): Promise<void> {
  await page.goto('/admin?pestana=costos')
  await expect(page.getByTestId('margen-valor-PROD-01')).toHaveText(/59,3/)
  await page.getByTestId('precio-insumo').selectOption('INS-01')
  await page.getByTestId('precio-valor').fill('56.00')
  await page.getByTestId('precio-enviar').click()
  await expect(page.getByTestId('precio-ok')).toBeVisible()
}
