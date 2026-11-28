// Simulador en el navegador del contrato de docs/agents/api-y-contratos.md (solo con VITE_API_MOCK=1).
// Estado en localStorage ('gramo-mock-db') para que /mesero, /cocina y /barra, en pestañas distintas,
// vean los mismos datos. El "SSE" simulado usa BroadcastChannel.
// Interruptores para pruebas (localStorage):
//   gramo-mock-sse = "off"        el flujo falla como detrás de un túnel sin SSE (obliga al sondeo)
//   gramo-mock-fallo = "pedido"   POST /pedidos responde 503 hasta que se quite
import type { Area, Comanda, EstadoComanda, ManejadoresFlujo, Pedido, Producto } from './client'
import { multiplicar, sumar } from '../lib/decimal'

// Menú oficial: data/oficial/01_menu.csv
const MENU: Producto[] = [
  { id: 'PROD-01', nombre: 'Silpancho Clásico Cochabambino', precio: '28.00', area: 'cocina' },
  { id: 'PROD-02', nombre: 'Silpancho Especial (Doble Huevo y Extra Carne)', precio: '35.00', area: 'cocina' },
  { id: 'PROD-03', nombre: 'Trancapecho (Silpancho en Pan)', precio: '22.00', area: 'cocina' },
  { id: 'PROD-04', nombre: 'Jugo de Naranja Natural (400 ml)', precio: '10.00', area: 'barra' },
  { id: 'PROD-05', nombre: 'Soda / Gaseosa Personal (500 ml)', precio: '8.00', area: 'barra' },
]

interface Db {
  siguientePedido: number
  siguienteComanda: number
  pedidos: Pedido[]
  comandas: Comanda[]
  claves: Record<string, number> // Idempotency-Key -> id de pedido
}

const CLAVE_DB = 'gramo-mock-db'
const CANAL = 'gramo-mock'
const ORDEN: EstadoComanda[] = ['pendiente', 'en_preparacion', 'listo', 'entregado']

const vacia = (): Db => ({ siguientePedido: 101, siguienteComanda: 1, pedidos: [], comandas: [], claves: {} })

function cargar(): Db {
  try {
    const v = localStorage.getItem(CLAVE_DB)
    if (v) return JSON.parse(v) as Db
  } catch {
    /* sin almacenamiento: base efímera */
  }
  return vacia()
}

let efimera: Db | null = null
function leerDb(): Db {
  return efimera ?? cargar()
}
function guardar(db: Db): void {
  try {
    localStorage.setItem(CLAVE_DB, JSON.stringify(db))
  } catch {
    efimera = db
  }
}

function bandera(nombre: string): string | null {
  try {
    return localStorage.getItem(nombre)
  } catch {
    return null
  }
}

function emitir(evento: 'comanda.creada' | 'comanda.estado', c: Comanda): void {
  const canal = new BroadcastChannel(CANAL)
  canal.postMessage({ evento, comanda: c })
  canal.close()
}

const error = (status: number, codigo: string, mensaje: string, detalle?: unknown) => ({
  status,
  cuerpo: { error: { codigo, mensaje, detalle } },
})
const ok = (cuerpo: unknown, status = 200) => ({ status, cuerpo })
const espera = (ms: number) => new Promise((r) => setTimeout(r, ms))

function estadoPedido(db: Db, pedidoId: number): EstadoComanda {
  const estados = db.comandas.filter((c) => c.pedido_id === pedidoId).map((c) => ORDEN.indexOf(c.estado))
  return ORDEN[estados.length ? Math.min(...estados) : 0]
}
const conEstado = (db: Db, p: Pedido): Pedido => ({ ...p, estado: estadoPedido(db, p.id) })

interface CuerpoPedido {
  modalidad?: string
  mesa?: number
  items?: { producto_id?: string; cantidad?: number }[]
}

function crearPedido(cuerpo: CuerpoPedido, clave: string | undefined) {
  if (!clave) return error(400, 'falta_clave', 'Falta la cabecera Idempotency-Key')
  if (bandera('gramo-mock-fallo') === 'pedido') return error(503, 'no_disponible', 'Servicio no disponible')
  const db = leerDb()
  const previo = db.claves[clave]
  if (previo !== undefined) return ok(conEstado(db, db.pedidos.find((p) => p.id === previo)!), 200) // reenvío: no duplica

  if (cuerpo.modalidad !== 'mesa' && cuerpo.modalidad !== 'llevar') return error(422, 'validacion', 'Modalidad inválida')
  if (cuerpo.modalidad === 'mesa' && !(Number.isInteger(cuerpo.mesa) && (cuerpo.mesa as number) > 0))
    return error(422, 'validacion', 'La mesa es obligatoria')
  const items = cuerpo.items ?? []
  if (items.length === 0) return error(422, 'validacion', 'El pedido no tiene productos')

  const lineas: Pedido['items'] = []
  for (const it of items) {
    const prod = MENU.find((m) => m.id === it.producto_id)
    if (!prod) return error(422, 'producto_desconocido', 'Producto inexistente', { producto_id: it.producto_id })
    if (!Number.isInteger(it.cantidad) || (it.cantidad as number) < 1)
      return error(422, 'validacion', 'Cantidad inválida', { producto_id: it.producto_id })
    lineas.push({
      producto_id: prod.id,
      nombre: prod.nombre,
      cantidad: it.cantidad as number,
      precio_unitario: prod.precio,
      subtotal: multiplicar(prod.precio, it.cantidad as number),
    })
  }
  const total = lineas.reduce((acc, l) => sumar(acc, l.subtotal), '0.00')
  const llevar = cuerpo.modalidad === 'llevar'
  const platos = lineas.filter((l) => MENU.find((m) => m.id === l.producto_id)!.area === 'cocina')
  const envases = llevar ? platos.reduce((n, l) => n + l.cantidad, 0) : 0 // 1 por plato; bebidas no
  const ahora = new Date().toISOString()
  const pedido: Pedido = {
    id: db.siguientePedido++,
    modalidad: cuerpo.modalidad,
    mesa: llevar ? null : (cuerpo.mesa as number),
    estado: 'pendiente',
    total,
    envases,
    creado_en: ahora,
    items: lineas,
  }
  const nuevas: Comanda[] = []
  for (const area of ['cocina', 'barra'] as const) {
    const delArea = lineas.filter((l) => MENU.find((m) => m.id === l.producto_id)!.area === area)
    if (delArea.length === 0) continue
    nuevas.push({
      id: db.siguienteComanda++,
      pedido_id: pedido.id,
      area,
      estado: 'pendiente',
      modalidad: pedido.modalidad,
      mesa: pedido.mesa,
      envases: area === 'cocina' ? envases : 0,
      creado_en: ahora,
      items: delArea.map((l) => ({ producto_id: l.producto_id, nombre: l.nombre, cantidad: l.cantidad })),
    })
  }
  db.pedidos.unshift(pedido)
  db.comandas.push(...nuevas)
  db.claves[clave] = pedido.id
  guardar(db)
  nuevas.forEach((c) => emitir('comanda.creada', c))
  return ok(pedido, 201)
}

function cambiarEstado(id: number, estado: unknown) {
  const db = leerDb()
  const c = db.comandas.find((x) => x.id === id)
  if (!c) return error(404, 'no_encontrada', 'Comanda inexistente')
  const destino = ORDEN.indexOf(estado as EstadoComanda)
  if (destino !== ORDEN.indexOf(c.estado) + 1)
    return error(409, 'transicion_invalida', 'Transición de estado no permitida', { de: c.estado, a: estado })
  c.estado = ORDEN[destino]
  guardar(db)
  emitir('comanda.estado', c)
  return ok(c)
}

export async function solicitudMock(
  metodo: string,
  ruta: string,
  cuerpo: unknown,
  cabeceras: Record<string, string>,
): Promise<{ status: number; cuerpo: unknown }> {
  await espera(120) // latencia de red simulada: deja ver los estados de carga
  const url = new URL(ruta, 'http://mock')
  const p = url.pathname
  if (metodo === 'GET' && p === '/health') return ok({ estado: 'ok', base: 'mock' })
  if (metodo === 'GET' && p === '/menu') return ok(MENU)
  if (metodo === 'POST' && p === '/pedidos') return crearPedido((cuerpo ?? {}) as CuerpoPedido, cabeceras['Idempotency-Key'])
  if (metodo === 'GET' && p === '/pedidos') {
    const db = leerDb()
    const limite = Number(url.searchParams.get('limite') ?? 20)
    return ok(db.pedidos.slice(0, limite).map((x) => conEstado(db, x)))
  }
  if (metodo === 'GET' && p === '/comandas') {
    const area = url.searchParams.get('area') as Area | null
    return ok(leerDb().comandas.filter((c) => c.estado !== 'entregado' && (!area || c.area === area)))
  }
  const m = /^\/comandas\/(\d+)$/.exec(p)
  if (metodo === 'PATCH' && m) return cambiarEstado(Number(m[1]), (cuerpo as { estado?: unknown } | undefined)?.estado)
  return error(404, 'no_encontrada', 'Ruta inexistente')
}

/** Flujo SSE simulado: mismos eventos que el real (comanda.creada, comanda.estado). */
export function flujoMock(area: Area, h: ManejadoresFlujo): () => void {
  if (bandera('gramo-mock-sse') === 'off') {
    const t = setTimeout(() => h.alFallar(true), 50)
    return () => clearTimeout(t)
  }
  const canal = new BroadcastChannel(CANAL)
  canal.onmessage = (e: MessageEvent<{ evento: string; comanda: Comanda }>) => {
    if (e.data.comanda.area === area) h.alComanda(e.data.comanda)
  }
  const t = setTimeout(() => h.alAbrir(), 50)
  return () => {
    clearTimeout(t)
    canal.close()
  }
}
