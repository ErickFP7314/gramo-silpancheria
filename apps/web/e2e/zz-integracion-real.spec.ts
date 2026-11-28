import { expect, test } from '@playwright/test'
import { pedidosOficiales, subirCarne } from './ayuda-pedidos'

// Integración contra la API REAL (no el simulador). Se corre a mano con E2E_REAL=1 y un preview compilado con VITE_API_URL.
test.skip(!process.env.E2E_REAL, 'solo con E2E_REAL=1 y la API real levantada')

test('escenario oficial de punta a punta contra la API real', async ({ browser }) => {
  test.setTimeout(120_000)
  const admin = await browser.newPage()
  await admin.goto('/admin?pestana=costos')
  await expect(admin.getByTestId('margen-valor-PROD-01')).toHaveText(/59,3/)
  await subirCarne(admin)
  await expect(admin.getByTestId('margen-valor-PROD-01')).toHaveText(/55,3/)
  await expect(admin.getByTestId('margen-valor-PROD-02')).toHaveText(/51,4/)
  await expect(admin.getByTestId('margen-valor-PROD-03')).toHaveText(/52,6/)

  const cocina = await browser.newPage()
  await cocina.goto('/cocina')
  const barra = await browser.newPage()
  await barra.goto('/barra')
  await expect(cocina.getByTestId('conexion')).toHaveAttribute('data-modo', /vivo|consulta/)

  const mesero = await browser.newPage()
  await mesero.goto('/mesero')
  await pedidosOficiales(mesero)

  await expect(cocina.getByTestId('columna-pendiente').getByTestId(/^comanda-/)).toHaveCount(3, { timeout: 15_000 })
  await expect(barra.getByTestId('columna-pendiente').getByTestId(/^comanda-/)).toHaveCount(3, { timeout: 15_000 })

  await admin.goto('/admin')
  await expect(admin.getByTestId('alerta-INS-01')).toBeVisible({ timeout: 15_000 })
  await expect(admin.getByTestId('alerta-INS-11')).toBeVisible()
  // Compras e IA con la forma real de la API (antes la pestaña se caía: regla/ia/precios en otro nivel).
  const errores: string[] = []
  admin.on('pageerror', (e) => errores.push(String(e)))
  await admin.goto('/admin?pestana=compras')
  await admin.getByRole('button', { name: /Generar recomendación|Generate recommendation/ }).click()
  await expect(admin.getByTestId('estado-recomendacion').first()).toBeVisible({ timeout: 45_000 })
  await admin.goto('/admin?pestana=evaluacion')
  await expect(admin.getByTestId('tabla-evaluacion').locator('tbody tr')).toHaveCount(4, { timeout: 15_000 })
  await expect(admin.getByTestId('chip-sintetico')).toBeVisible()
  await expect(admin.getByTestId('tabla-evaluacion')).toContainText('36,3')
  await expect(admin.getByTestId('tabla-evaluacion')).toContainText('92')
  expect(errores).toEqual([])
  await admin.screenshot({ path: 'test-results/integracion-compras.png', fullPage: true })
  await admin.goto('/admin')
  await admin.screenshot({ path: 'test-results/integracion-admin.png', fullPage: true })
  await cocina.screenshot({ path: 'test-results/integracion-cocina.png' })
})
