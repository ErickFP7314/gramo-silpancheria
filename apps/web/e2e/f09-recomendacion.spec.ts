import { expect, test } from '@playwright/test'
import { pedidosOficiales, subirCarne } from './ayuda-pedidos'

// La recomendación enlatada (propuesta para INS-01) existe desde el inicio; tras el escenario
// el stock es 440 g y las cifras de la propuesta se recalculan con él.

async function conEscenario(page: import('@playwright/test').Page) {
  await subirCarne(page)
  await pedidosOficiales(page)
  await page.goto('/admin?pestana=compras')
  await expect(page.getByTestId('recomendacion-1')).toHaveAttribute('data-estado', 'propuesta')
}

test('F09: la propuesta se ve junto a la regla de siempre, con explicación, fuente y opciones de precio', async ({ page }) => {
  await conEscenario(page)
  await expect(page.getByTestId('insignia-compras')).toHaveText('1')
  await expect(page.getByTestId('tile-regla')).toContainText('2')
  await expect(page.getByTestId('tile-regla')).toContainText('560') // 2 × 1 500 − 440
  await expect(page.getByTestId('tile-gramo')).toContainText('4' + ' ' + '220') // 3 160 + 1 500 − 440
  await expect(page.getByTestId('tile-gramo')).toContainText('236,32') // 4 220 g × 0,056 Bs/g
  await expect(page.getByTestId('chip-sintetico').first()).toBeVisible()
  await expect(page.getByTestId('fuente-explicacion')).toBeVisible()
  await expect(page.getByTestId('explicacion')).toContainText('440')
  await expect(page.getByText('Gramo calculó las cifras; el texto solo las explica.')).toBeVisible()
  // Opciones de precio 28 / 30 / 31 con margen y platito
  for (const [p, m] of [['28.00', '55,3'], ['30.00', '58,3'], ['31.00', '59,6']]) {
    const o = page.getByTestId(`opcion-precio-${p}`)
    await expect(o).toContainText(m)
    await expect(o.getByTestId('platito')).toBeVisible()
  }
  await expect(page.getByTestId('opcion-precio-31.00')).toContainText('Recupera el margen')
})

test('F09: aprobar pide confirmación en la página y deja auditoría', async ({ page }) => {
  await conEscenario(page)
  await page.getByTestId('btn-aprobar').click()
  await expect(page.getByTestId('confirmacion')).toBeVisible()
  await expect(page.getByTestId('recomendacion-1')).toHaveAttribute('data-estado', 'propuesta') // aún no decidió
  await page.getByTestId('btn-confirmar').click()
  const rec = page.getByTestId('recomendacion-1')
  await expect(rec).toHaveAttribute('data-estado', 'aprobada')
  await expect(rec.getByTestId('estado-recomendacion')).toHaveText('Aprobada')
  await expect(rec.getByTestId('resultado')).toContainText('236,32')
  await expect(rec.getByTestId('auditoria')).toContainText('Aprobada por Administrador')
  await expect(rec.getByTestId('btn-aprobar')).toHaveCount(0)
  await expect(page.getByTestId('insignia-compras')).toHaveCount(0)
})

test('F09: cancelar la confirmación no decide nada', async ({ page }) => {
  await conEscenario(page)
  await page.getByTestId('btn-rechazar').click()
  await page.getByTestId('btn-cancelar').click()
  await expect(page.getByTestId('confirmacion')).toHaveCount(0)
  await expect(page.getByTestId('recomendacion-1')).toHaveAttribute('data-estado', 'propuesta')
})

test('F09: editar la cantidad queda como editada con la cantidad y el costo del administrador', async ({ page }) => {
  await conEscenario(page)
  await page.getByTestId('btn-editar').click()
  await page.getByTestId('editar-cantidad').fill('0')
  await page.getByTestId('btn-confirmar').click()
  await expect(page.getByTestId('editar-cantidad')).toHaveAttribute('aria-invalid', 'true')
  await page.getByTestId('editar-cantidad').fill('3000')
  await page.getByTestId('btn-confirmar').click()
  const rec = page.getByTestId('recomendacion-1')
  await expect(rec).toHaveAttribute('data-estado', 'editada')
  await expect(rec.getByTestId('resultado')).toContainText('3' + ' ' + '000')
  await expect(rec.getByTestId('resultado')).toContainText('168,00')
  await expect(rec.getByTestId('auditoria')).toContainText('Editada por Administrador')
})

test('F09: rechazar deja la propuesta rechazada, sin compra, y se puede generar otra', async ({ page }) => {
  await conEscenario(page)
  await page.getByTestId('btn-rechazar').click()
  await page.getByTestId('btn-confirmar').click()
  const rec = page.getByTestId('recomendacion-1')
  await expect(rec).toHaveAttribute('data-estado', 'rechazada')
  await expect(rec.getByTestId('resultado')).toHaveCount(0)
  await expect(rec.getByTestId('auditoria')).toContainText('Rechazada por Administrador')

  await page.getByTestId('btn-generar').click()
  await expect(page.getByTestId('recomendacion-2')).toHaveAttribute('data-estado', 'propuesta')
  await expect(page.getByTestId('bandeja').getByRole('listitem')).toHaveCount(2)
  // La nueva se arma sobre la alerta abierta más reciente (la carne, INS-01)
  await expect(page.getByTestId('recomendacion-2')).toContainText('Carne de res')
  // La decisión sobrevive a recargar
  await page.reload()
  await page.getByTestId('bandeja-1').click()
  await expect(page.getByTestId('recomendacion-1')).toHaveAttribute('data-estado', 'rechazada')
})

test('F09: en inglés los textos y los números cambian de formato', async ({ page }) => {
  await conEscenario(page)
  await page.getByTestId('idioma-toggle').click()
  await expect(page.getByText('Gramo calculated the figures; the text only explains them.')).toBeVisible()
  await expect(page.getByTestId('tile-gramo')).toContainText('4,220')
  await expect(page.getByTestId('tile-gramo')).toContainText('236.32')
  await expect(page.getByTestId('btn-aprobar')).toHaveText('Approve')
})
