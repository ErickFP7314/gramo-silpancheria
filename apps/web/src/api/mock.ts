// Simulador en el navegador del contrato de docs/agents/api-y-contratos.md (solo con VITE_API_MOCK=1).
// Estado en localStorage ('gramo-mock-db') para que /mesero, /cocina y /barra, en pestañas distintas,
// vean los mismos datos. El "SSE" simulado usa BroadcastChannel.
// Interruptores para pruebas (localStorage):
//   gramo-mock-sse = "off"        el flujo falla como detrás de un túnel sin SSE (obliga al sondeo)
//   gramo-mock-fallo = "pedido"   POST /pedidos responde 503 hasta que se quite
import type {
  AccionDecision,
  Alerta,
  Area,
  Comanda,
  CompraSugerida,
  CostoProducto,
  Evaluacion,
  EstadoComanda,
  ManejadoresFlujo,
  Movimiento,
  Pedido,
  Producto,
  Recomendacion,
} from './client'
import { comparar, multiplicar, multiplicarDec, redondear, restar, sumar } from '../lib/decimal'
import {
  INSUMOS,
  INSUMO_ENVASE,
  RECETAS,
  calcular,
  insumoPorId,
  insumosDe,
  kardexInicial,
  preciosIniciales,
  saldosDe,
  stockInicial,
  type Precios,
} from './mock-datos'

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
  precios: Precios // Bs por unidad base vigente de cada insumo
  costosAntes: Record<string, { costo: string; margen: string }> | null // foto previa al último cambio de precio
  stock: Record<string, string>
  kardex: Movimiento[]
  siguienteMov: number
  alertas: Alerta[]
  siguienteAlerta: number
  recomendaciones: Recomendacion[]
  siguienteRec: number
}

const CLAVE_DB = 'gramo-mock-db'
const CANAL = 'gramo-mock'
const ORDEN: EstadoComanda[] = ['pendiente', 'en_preparacion', 'listo', 'entregado']

const CANAL_ALERTAS = 'gramo-mock-alertas'
const APERTURA = '2026-11-28T08:00:00-04:00'

// Recomendación enlatada en estado «propuesta»: las cifras se recalculan en vivo con el stock y los precios actuales.
const recomendacionInicial = (): Recomendacion => ({
  id: 1,
  insumo_id: 'INS-01',
  nombre: 'Carne de res',
  motivo: 'manual',
  estado: 'propuesta',
  creada_en: new Date().toISOString(),
  explicacion: '',
  explicacion_fuente: 'plantilla',
})

const vacia = (): Db => ({
  siguientePedido: 101,
  siguienteComanda: 1,
  pedidos: [],
  comandas: [],
  claves: {},
  precios: preciosIniciales(),
  costosAntes: null,
  stock: stockInicial(),
  kardex: kardexInicial(APERTURA),
  siguienteMov: INSUMOS.length + 1,
  alertas: [],
  siguienteAlerta: 1,
  recomendaciones: [recomendacionInicial()],
  siguienteRec: 2,
})

function cargar(): Db {
  try {
    const v = localStorage.getItem(CLAVE_DB)
    if (v) return { ...vacia(), ...(JSON.parse(v) as Partial<Db>) }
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
  descontarStock(db, pedido)
  db.pedidos.unshift(pedido)
  db.comandas.push(...nuevas)
  db.claves[clave] = pedido.id
  guardar(db)
  nuevas.forEach((c) => emitir('comanda.creada', c))
  return ok(pedido, 201)
}

// ---- Inventario: el stock solo cambia con movimientos de kardex (regla 2) ----

function descontarStock(db: Db, pedido: Pedido): void {
  const consumo: Record<string, string> = {}
  for (const l of pedido.items)
    for (const [ins, cant] of RECETAS[l.producto_id] ?? [])
      consumo[ins] = sumar(consumo[ins] ?? '0', multiplicar(cant, l.cantidad))
  if (pedido.envases > 0) consumo[INSUMO_ENVASE] = String(pedido.envases)
  for (const ins of INSUMOS) {
    const c = consumo[ins.id]
    if (!c) continue
    const saldo = restar(db.stock[ins.id], c)
    db.stock[ins.id] = saldo
    db.kardex.push({
      id: db.siguienteMov++,
      insumo_id: ins.id,
      tipo: ins.id === INSUMO_ENVASE ? 'envase' : 'venta',
      cantidad: '-' + c,
      saldo,
      referencia: `PED-${pedido.id}`,
      creado_en: pedido.creado_en,
    })
    const abierta = db.alertas.find((a) => a.insumo_id === ins.id && a.abierta)
    if (abierta) abierta.cantidad = saldo // la alerta abierta muestra el saldo actual
    if (!abierta && comparar(saldo, ins.minimo) < 0) {
      const alerta: Alerta = {
        id: db.siguienteAlerta++,
        insumo_id: ins.id,
        nombre: ins.nombre,
        unidad: ins.unidad,
        cantidad: saldo,
        minimo: ins.minimo,
        abierta: true,
        creada_en: pedido.creado_en,
      }
      db.alertas.push(alerta)
      const canal = new BroadcastChannel(CANAL_ALERTAS)
      canal.postMessage(alerta)
      canal.close()
    }
  }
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

// ---- Costos y precios ----

function costos(db: Db): CostoProducto[] {
  return MENU.map((m) => {
    const ahora = calcular(m.id, m.precio, db.precios)
    const antes = db.costosAntes?.[m.id]
    return {
      producto_id: m.id,
      nombre: m.nombre,
      precio: m.precio,
      costo: redondear(ahora.costo, 2),
      margen: ahora.margen,
      ...(antes ? { costo_antes: redondear(antes.costo, 2), margen_antes: antes.margen } : {}),
      insumos: insumosDe(m.id, db.precios),
    }
  })
}

function registrarPrecio(cuerpo: { proveedor_id?: string; insumo_id?: string; precio?: string; unidad_precio?: string }) {
  const ins = insumoPorId(cuerpo.insumo_id ?? '')
  if (!ins) return error(422, 'insumo_desconocido', 'Insumo inexistente', { insumo_id: cuerpo.insumo_id })
  if (cuerpo.unidad_precio !== 'Bs/kg') return error(422, 'validacion', 'Unidad de precio no soportada')
  if (!/^\d+(\.\d+)?$/.test(String(cuerpo.precio ?? '')) || comparar(String(cuerpo.precio), '0') <= 0)
    return error(422, 'validacion', 'El precio debe ser mayor que cero')
  const db = leerDb()
  const antes = Object.fromEntries(MENU.map((m) => [m.id, calcular(m.id, m.precio, db.precios)]))
  db.costosAntes = antes
  const unitario = multiplicarDec(String(cuerpo.precio), '0.001') // Bs/kg -> Bs/g
  db.precios[ins.id] = unitario
  guardar(db)
  const afectados = MENU.flatMap((m) => {
    const d = calcular(m.id, m.precio, db.precios)
    if (comparar(d.costo, antes[m.id].costo) === 0) return []
    return [
      {
        producto_id: m.id,
        nombre: m.nombre,
        precio: m.precio,
        costo_antes: redondear(antes[m.id].costo, 2),
        costo_despues: redondear(d.costo, 2),
        margen_antes: antes[m.id].margen,
        margen_despues: d.margen,
      },
    ]
  })
  return ok(
    {
      precio_id: Date.now(),
      insumo_id: ins.id,
      proveedor_id: cuerpo.proveedor_id ?? ins.proveedor_id,
      precio_unitario: unitario,
      vigente_desde: new Date().toISOString(),
      afectados,
    },
    201,
  )
}

// ---- Compras sugeridas y recomendaciones (F08/F09; origen sintético) ----

const PRONOSTICO: Record<string, string> = { 'INS-01': '3160', 'INS-11': '4000' }
const VIDA_UTIL: Record<string, number> = { 'INS-01': 3, 'INS-11': 2 }
const PRODUCTO_PRINCIPAL: Record<string, { id: string; precios: string[] }> = {
  'INS-01': { id: 'PROD-01', precios: ['28.00', '30.00', '31.00'] },
  'INS-11': { id: 'PROD-04', precios: ['10.00', '11.00', '12.00'] },
}
const ETIQUETAS = ['actual', 'intermedio', 'recupera_margen']

const positivo = (a: string): string => (comparar(a, '0') > 0 ? a : '0')

function compraSugerida(db: Db, insumoId: string): CompraSugerida | null {
  const ins = insumoPorId(insumoId)
  if (!ins) return null
  const stock = db.stock[ins.id]
  const precio = db.precios[ins.id]
  const pron = PRONOSTICO[ins.id] ?? ins.minimo
  const regla = positivo(restar(multiplicarDec(ins.minimo, '2'), stock)) // reponer hasta 2 veces el mínimo
  const ia = positivo(restar(sumar(pron, ins.minimo), stock)) // cubrir mañana y volver al mínimo
  const prod = PRODUCTO_PRINCIPAL[ins.id]
  return {
    insumo: ins.id,
    nombre: ins.nombre,
    unidad: ins.unidad,
    stock,
    minimo: ins.minimo,
    regla: {
      cantidad: regla,
      costo: redondear(multiplicarDec(regla, precio), 2),
      explicacion_corta: 'Regla de siempre: reponer hasta 2 veces el mínimo',
    },
    ia: {
      cantidad: ia,
      costo: redondear(multiplicarDec(ia, precio), 2),
      pronostico: pron,
      vida_util_dias: VIDA_UTIL[ins.id] ?? 5,
    },
    precios: prod
      ? prod.precios.map((p, i) => ({
          precio: p,
          margen: calcular(prod.id, p, db.precios).margen,
          etiqueta: ETIQUETAS[i],
        }))
      : [],
    origen: 'sintetico',
  }
}

/** Explicación de plantilla: solo repite cifras de los campos estructurados. */
function explicar(c: CompraSugerida): string {
  return `Quedan ${redondear(c.stock, 0)} ${c.unidad} y el mínimo es ${redondear(c.minimo, 0)} ${c.unidad}. Se espera una demanda de ${redondear(c.ia.pronostico, 0)} ${c.unidad} y la vida útil es de ${c.ia.vida_util_dias} días. Comprar ${redondear(c.ia.cantidad, 0)} ${c.unidad} cubre ese consumo y vuelve al mínimo.`
}

function vistaRecomendacion(db: Db, r: Recomendacion): Recomendacion {
  if (r.estado !== 'propuesta') return r // las decididas conservan la foto del momento
  const compra = compraSugerida(db, r.insumo_id)
  return { ...r, compra: compra ?? undefined, explicacion: compra ? explicar(compra) : r.explicacion }
}

function recomendar(motivo: unknown) {
  if (motivo !== 'cambio_precio' && motivo !== 'alerta' && motivo !== 'manual') return error(422, 'validacion', 'Motivo inválido')
  const db = leerDb()
  const abierta = [...db.alertas].reverse().find((a) => a.abierta)
  const ins = insumoPorId(abierta?.insumo_id ?? 'INS-01')!
  const r: Recomendacion = {
    id: db.siguienteRec++,
    insumo_id: ins.id,
    nombre: ins.nombre,
    motivo,
    estado: 'propuesta',
    creada_en: new Date().toISOString(),
    explicacion: '',
    explicacion_fuente: 'plantilla',
  }
  db.recomendaciones.unshift(r)
  guardar(db)
  return ok(vistaRecomendacion(db, r), 201)
}

function decidir(id: number, cuerpo: { accion?: AccionDecision; cambios?: { cantidad?: string } }) {
  const db = leerDb()
  const r = db.recomendaciones.find((x) => x.id === id)
  if (!r) return error(404, 'no_encontrada', 'Recomendación inexistente')
  if (r.estado !== 'propuesta') return error(409, 'ya_decidida', 'La recomendación ya fue decidida', { estado: r.estado })
  const vista = vistaRecomendacion(db, r)
  const compra = vista.compra!
  const precio = db.precios[r.insumo_id]
  let cantidad = compra.ia.cantidad
  if (cuerpo.accion === 'editar') {
    const q = String(cuerpo.cambios?.cantidad ?? '')
    if (!/^\d+(\.\d+)?$/.test(q) || comparar(q, '0') <= 0) return error(422, 'validacion', 'La cantidad debe ser mayor que cero')
    cantidad = q
    r.cambios = { cantidad: q }
    r.estado = 'editada'
  } else if (cuerpo.accion === 'aprobar') r.estado = 'aprobada'
  else if (cuerpo.accion === 'rechazar') r.estado = 'rechazada'
  else return error(422, 'validacion', 'Acción inválida')
  r.compra = compra
  r.explicacion = vista.explicacion
  r.decidida_por = 'Administrador'
  r.decidida_en = new Date().toISOString()
  r.resultado = r.estado === 'rechazada' ? null : { cantidad, costo: redondear(multiplicarDec(cantidad, precio), 2) }
  guardar(db)
  return ok(r)
}

const EVALUACION: Evaluacion = {
  generado_en: '2026-11-28T07:00:00-04:00',
  origen: 'sintetico',
  columnas: [
    { clave: 'metodo', etiqueta: 'Método' },
    { clave: 'wape', etiqueta: 'WAPE %' },
    { clave: 'quiebres', etiqueta: 'Quiebres' },
    { clave: 'merma_bs', etiqueta: 'Merma Bs' },
  ],
  filas: [
    { metodo: 'Promedio móvil 4 semanas (regla tradicional)', wape: '21.4', quiebres: '9', merma_bs: '412.00' },
    { metodo: 'SeasonalNaive', wape: '18.9', quiebres: '7', merma_bs: '365.50' },
    { metodo: 'AutoETS', wape: '15.2', quiebres: '4', merma_bs: '288.00' },
    { metodo: 'Gramo (pronóstico + vida útil)', wape: '14.6', quiebres: '3', merma_bs: '241.75' },
  ],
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
  if (metodo === 'GET' && p === '/costos') return ok(costos(leerDb()))
  if (metodo === 'POST' && p === '/precios') return registrarPrecio((cuerpo ?? {}) as Parameters<typeof registrarPrecio>[0])
  if (metodo === 'GET' && p === '/inventario/saldos') return ok(saldosDe(leerDb().stock))
  if (metodo === 'GET' && p === '/inventario/kardex') {
    const ins = url.searchParams.get('insumo')
    return ok(leerDb().kardex.filter((k) => !ins || k.insumo_id === ins).reverse())
  }
  if (metodo === 'GET' && p === '/alertas') {
    const abiertas = url.searchParams.get('abiertas') === 'true'
    return ok(leerDb().alertas.filter((a) => !abiertas || a.abierta))
  }
  if (metodo === 'GET' && p === '/ia/compra-sugerida') {
    const c = compraSugerida(leerDb(), url.searchParams.get('insumo') ?? '')
    return c ? ok(c) : error(404, 'no_encontrada', 'Insumo inexistente')
  }
  if (metodo === 'GET' && p === '/recomendaciones') {
    const db = leerDb()
    return ok(db.recomendaciones.map((r) => vistaRecomendacion(db, r)))
  }
  if (metodo === 'POST' && p === '/ia/recomendar') return recomendar((cuerpo as { motivo?: unknown } | undefined)?.motivo)
  const d = /^\/recomendaciones\/(\d+)\/decision$/.exec(p)
  if (metodo === 'POST' && d) return decidir(Number(d[1]), (cuerpo ?? {}) as Parameters<typeof decidir>[1])
  if (metodo === 'GET' && p === '/ia/evaluacion') return ok(EVALUACION)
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

/** SSE simulado de alertas (alerta.creada). */
export function flujoAlertasMock(h: { alAbrir: () => void; alFallar: (cerrado: boolean) => void; alAlerta: (a: Alerta) => void }): () => void {
  if (bandera('gramo-mock-sse') === 'off') {
    const t = setTimeout(() => h.alFallar(true), 50)
    return () => clearTimeout(t)
  }
  const canal = new BroadcastChannel(CANAL_ALERTAS)
  canal.onmessage = (e: MessageEvent<Alerta>) => h.alAlerta(e.data)
  const t = setTimeout(() => h.alAbrir(), 50)
  return () => {
    clearTimeout(t)
    canal.close()
  }
}
