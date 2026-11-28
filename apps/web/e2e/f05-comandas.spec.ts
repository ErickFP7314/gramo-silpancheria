import { expect, test } from '@playwright/test'
import { enviar, pedido101, pedido102 } from './ayuda-pedidos'

test('F05: el pedido #101 llega por SSE: solo platos en cocina, solo bebidas en barra', async ({ context }) => {
  const mesero = await context.newPage()
  const cocina = await context.newPage()
  const barra = await context.newPage()
  await cocina.goto('/cocina')
  await barra.goto('/barra')
  await expect(cocina.getByTestId('estado-vacio')).toBeVisible()
  await expect(cocina.getByTestId('conexion')).toHaveAttribute('data-modo', 'vivo')

  await pedido101(mesero)
  await enviar(mesero)

  const enCocina = cocina.getByTestId('columna-pendiente').getByTestId(/^comanda-/)
  await expect(enCocina).toHaveCount(1)
  await expect(enCocina).toContainText('#101')
  await expect(enCocina).toContainText('Silpancho Clásico')
  await expect(enCocina).not.toContainText('Jugo')
  await expect(enCocina.getByTestId('insignia-llevar')).toHaveCount(0)

  const enBarra = barra.getByTestId('columna-pendiente').getByTestId(/^comanda-/)
  await expect(enBarra).toHaveCount(1)
  await expect(enBarra).toContainText('Jugo de Naranja')
  await expect(enBarra).not.toContainText('Silpancho')
  await expect(barra.getByTestId('conexion')).toHaveAttribute('data-modo', 'vivo')
})

test('F05: un toque por transición Pendiente -> En preparación -> Listo -> Entregado, y el mesero lo ve', async ({ context }) => {
  const mesero = await context.newPage()
  await pedido101(mesero)
  await enviar(mesero)
  const cocina = await context.newPage()
  await cocina.goto('/cocina')

  const tarjeta = cocina.getByTestId(/^comanda-/)
  await expect(cocina.getByTestId('columna-pendiente').getByTestId(/^comanda-/)).toHaveCount(1)
  await tarjeta.getByRole('button').click()
  await expect(cocina.getByTestId('columna-en_preparacion').getByTestId(/^comanda-/)).toHaveCount(1)
  await expect(cocina.getByTestId('columna-pendiente').getByTestId(/^comanda-/)).toHaveCount(0)
  await tarjeta.getByRole('button').click()
  await expect(cocina.getByTestId('columna-listo').getByTestId(/^comanda-/)).toHaveCount(1)

  // El pedido mezcla cocina y barra: sigue "pendiente" para el mesero hasta que barra avance.
  await expect(mesero.getByTestId('reciente-101').getByTestId('estado-chip')).toHaveAttribute('data-estado', 'pendiente', { timeout: 8000 })
  const barra = await context.newPage()
  await barra.goto('/barra')
  await barra.getByTestId(/^comanda-/).getByRole('button').click()
  await barra.getByTestId(/^comanda-/).getByRole('button').click()
  await expect(mesero.getByTestId('reciente-101').getByTestId('estado-chip')).toHaveAttribute('data-estado', 'listo', { timeout: 8000 })

  await tarjeta.getByRole('button').click() // Entregado: sale de la pantalla
  await expect(cocina.getByTestId(/^comanda-/)).toHaveCount(0)
  await expect(cocina.getByTestId('estado-vacio')).toBeVisible()
})

test('F05: para llevar muestra la insignia y los 8 envases solo en cocina', async ({ context }) => {
  const mesero = await context.newPage()
  await pedido102(mesero)
  await enviar(mesero)
  const cocina = await context.newPage()
  await cocina.goto('/cocina')
  const tarjeta = cocina.getByTestId(/^comanda-/)
  await expect(tarjeta).toHaveCount(1)
  await expect(tarjeta.getByTestId('insignia-llevar')).toBeVisible()
  await expect(tarjeta.getByTestId('envases')).toContainText('8')
  await expect(tarjeta).toContainText('Trancapecho')
  await expect(tarjeta).not.toContainText('Soda')
  const barra = await context.newPage()
  await barra.goto('/barra')
  await expect(barra.getByTestId(/^comanda-/)).toContainText('Soda')
  await expect(barra.getByTestId('envases')).toHaveCount(0)
})

test('F05: si el SSE no está disponible pasa solo a consultar cada 2 s sin perder comandas', async ({ context }) => {
  await context.addInitScript(() => localStorage.setItem('gramo-mock-sse', 'off'))
  const cocina = await context.newPage()
  await cocina.goto('/cocina')
  await expect(cocina.getByTestId('conexion')).toHaveAttribute('data-modo', 'sondeo')

  const mesero = await context.newPage()
  await pedido101(mesero)
  await enviar(mesero)
  const tarjeta = cocina.getByTestId(/^comanda-/)
  await expect(tarjeta).toHaveCount(1, { timeout: 6000 })
  await expect(tarjeta).toContainText('#101')

  // Un cambio hecho en otra pantalla también llega por consulta.
  const otra = await context.newPage()
  await otra.goto('/cocina')
  await otra.getByTestId(/^comanda-/).getByRole('button').click()
  await expect(cocina.getByTestId('columna-en_preparacion').getByTestId(/^comanda-/)).toHaveCount(1, { timeout: 6000 })
})
