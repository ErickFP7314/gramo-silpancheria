import { expect, test } from '@playwright/test'
import { pedidosOficiales, subirCarne } from './ayuda-pedidos'

test('F06: subir la carne de 48 a 56 recalcula los márgenes al instante (55,3 / 51,4 / 52,6)', async ({ page }) => {
  await page.goto('/admin?pestana=costos')
  // Antes del cambio: 59,3 / 56,0 / 56,6 / 64,0 / 43,8
  await expect(page.getByTestId('margen-valor-PROD-02')).toHaveText(/56,0/)
  await subirCarne(page)

  await expect(page.getByTestId('margen-valor-PROD-01')).toHaveText(/55,3/)
  await expect(page.getByTestId('margen-valor-PROD-02')).toHaveText(/51,4/)
  await expect(page.getByTestId('margen-valor-PROD-03')).toHaveText(/52,6/)
  // Los platos sin carne no cambian
  await expect(page.getByTestId('margen-valor-PROD-04')).toHaveText(/64,0/)
  await expect(page.getByTestId('margen-valor-PROD-05')).toHaveText(/43,8/)
  // Costos exactos del escenario, con el redondeo HALF_UP del jurado (9,545 y 10,425)
  await expect(page.getByTestId('costo-PROD-01')).toContainText('11,40 → 12,52')
  await expect(page.getByTestId('costo-PROD-02')).toContainText('15,40 → 17,00')
  await expect(page.getByTestId('costo-PROD-03')).toContainText('9,55 → 10,43')
  // Chip de baja en locoto solo donde cambió
  await expect(page.getByTestId('margen-PROD-01').getByTestId('chip-delta')).toContainText('-4,0')
  await expect(page.getByTestId('margen-PROD-04').getByTestId('chip-delta')).toHaveCount(0)

  // En Costos, un platito por producto, con título localizado
  await expect(page.getByTestId('tabla-margenes').getByTestId('platito')).toHaveCount(5)
  await expect(page.getByTestId('margen-PROD-01').locator('title')).toHaveText(/Margen 55,3/)

  // El resumen muestra el aviso y los mismos márgenes, en lista compacta sin platitos (pedido del equipo)
  await page.getByTestId('pestana-resumen').click()
  await expect(page.getByTestId('aviso-precio')).toContainText('56,00')
  await expect(page.getByTestId('margen-valor-PROD-03')).toHaveText(/52,6/)
  await expect(page.getByTestId('tabla-margenes').getByTestId('platito')).toHaveCount(0)
})

test('F06: en inglés el margen y los decimales usan el formato del idioma', async ({ page }) => {
  await subirCarne(page)
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByTestId('margen-valor-PROD-01')).toHaveText('55.3%')
  await expect(page.getByTestId('costo-PROD-03')).toContainText('9.55 → 10.43')
})

test('F06: los tres pedidos del escenario descuentan stock y levantan solo las alertas de carne y naranja', async ({ context }) => {
  const admin = await context.newPage()
  await admin.goto('/admin')
  await expect(admin.getByTestId('sin-alertas')).toBeVisible()
  await expect(admin.getByTestId('alertas-conexion')).toHaveAttribute('data-modo', 'vivo')

  const mesero = await context.newPage()
  await pedidosOficiales(mesero)

  // Alertas por SSE: exactamente INS-01 y INS-11
  await expect(admin.getByTestId('alerta-INS-01')).toBeVisible()
  await expect(admin.getByTestId('alerta-INS-11')).toBeVisible()
  await expect(admin.getByTestId(/^alerta-INS-/)).toHaveCount(2)
  await expect(admin.getByTestId('alertas-total')).toHaveText('2')
  await expect(admin.getByTestId('insignia-inventario')).toHaveText('2')
  await expect(admin.getByTestId('alerta-INS-01')).toContainText('440')
  await expect(admin.getByTestId('alerta-INS-11')).toContainText('500')

  // Ventas del día: 208 + 216 + 80
  await expect(admin.getByTestId('ventas-hoy')).toHaveText(/504,00/)
  await expect(admin.getByTestId('pedidos-hoy')).toHaveText('3')

  // Rieles: solo dos bajo mínimo
  await expect(admin.getByTestId('riel-INS-01')).toHaveAttribute('data-bajo', 'si')
  await expect(admin.getByTestId('riel-INS-11')).toHaveAttribute('data-bajo', 'si')
  await expect(admin.locator('[data-testid^="riel-"][data-bajo="si"]')).toHaveCount(2)
  await expect(admin.locator('[data-testid^="riel-"][data-bajo="no"]')).toHaveCount(11)
})

test('F06: el inventario muestra el saldo final del escenario y el kardex de la carne', async ({ page }) => {
  await pedidosOficiales(page)
  await page.goto('/admin?pestana=inventario')
  await expect(page.getByTestId('riel-INS-02')).toContainText('3\u202f440')
  await expect(page.getByTestId('riel-INS-13')).toContainText('92')
  await page.getByTestId('kardex-insumo').selectOption('INS-01')
  const filas = page.getByTestId('kardex').locator('tbody tr')
  await expect(filas).toHaveCount(4) // saldo inicial + 3 pedidos
  await expect(filas.first()).toContainText('440') // movimiento más nuevo primero: saldo final
  await expect(filas.last()).toContainText('2' + ' ' + '500')
})

test('F06: si el SSE de alertas falla, pasa a consultar cada 3 s y las alertas aparecen igual', async ({ context }) => {
  const admin = await context.newPage()
  await admin.addInitScript(() => localStorage.setItem('gramo-mock-sse', 'off'))
  await admin.goto('/admin')
  await expect(admin.getByTestId('alertas-conexion')).toHaveAttribute('data-modo', 'sondeo')
  const mesero = await context.newPage()
  await pedidosOficiales(mesero)
  await expect(admin.getByTestId('alerta-INS-01')).toBeVisible({ timeout: 10000 })
  await expect(admin.getByTestId(/^alerta-INS-/)).toHaveCount(2)
})

test('F06: validaciones del formulario de precio y pestañas sin errores', async ({ page }) => {
  await page.goto('/admin?pestana=costos')
  await page.getByTestId('precio-valor').fill('abc')
  await page.getByTestId('precio-enviar').click()
  await expect(page.getByTestId('precio-ok')).toHaveCount(0)
  await expect(page.getByTestId('precio-valor')).toHaveAttribute('aria-invalid', 'true')
  for (const clave of ['inventario', 'compras', 'evaluacion', 'resumen']) {
    await page.getByTestId(`pestana-${clave}`).click()
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
  }
})

test('F06: la evaluación se muestra como tabla y está etiquetada como sintética', async ({ page }) => {
  await page.goto('/admin?pestana=evaluacion')
  await expect(page.getByTestId('tabla-evaluacion').locator('tbody tr')).toHaveCount(4)
  await expect(page.getByTestId('chip-sintetico')).toBeVisible()
})
