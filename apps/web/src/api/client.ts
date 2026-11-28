// Cliente de API tipado. Contrato: docs/agents/api-y-contratos.md
// Montos y cantidades decimales viajan como string ("12.52"), nunca como number.
// Con VITE_API_MOCK=1 las llamadas van a un simulador del mismo contrato (src/api/mock.ts);
// sin esa variable, la API real es el valor por defecto.

export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
export const MODO_MOCK: boolean = import.meta.env.VITE_API_MOCK === '1' || import.meta.env.VITE_API_MOCK === 'true'

export type Decimal = string
export type Area = 'cocina' | 'barra'
export type EstadoComanda = 'pendiente' | 'en_preparacion' | 'listo' | 'entregado'
export type Modalidad = 'mesa' | 'llevar'

export interface ErrorApi {
  error: { codigo: string; mensaje: string; detalle?: unknown }
}

export interface Salud {
  estado: string
  base: string
}

export interface Producto {
  id: string // "PROD-01" (id del menú oficial)
  nombre: string // nombre del menú: nunca se traduce
  precio: Decimal
  area: Area
}

export interface ItemPedido {
  producto_id: string
  cantidad: number
}

export interface NuevoPedido {
  modalidad: Modalidad
  mesa?: number
  items: ItemPedido[]
}

export interface LineaPedido {
  producto_id: string
  nombre: string
  cantidad: number
  precio_unitario: Decimal
  subtotal: Decimal
}

export interface Pedido {
  id: number // número visible del pedido (101, 102, ...)
  modalidad: Modalidad
  mesa: number | null
  estado: EstadoComanda // el menos avanzado de sus comandas
  total: Decimal
  envases: number // 1 por plato si es para llevar; 0 en mesa
  creado_en: string // ISO-8601 con zona
  items: LineaPedido[]
}

export interface LineaComanda {
  producto_id: string
  nombre: string
  cantidad: number
}

export interface Comanda {
  id: number
  pedido_id: number
  area: Area
  estado: EstadoComanda
  modalidad: Modalidad
  mesa: number | null
  envases: number // solo la comanda de cocina de un pedido para llevar lo trae > 0
  creado_en: string
  items: LineaComanda[]
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public cuerpo: ErrorApi | null,
  ) {
    super(cuerpo?.error?.mensaje ?? `HTTP ${status}`)
  }
}

interface Respuesta {
  status: number
  cuerpo: unknown
}

async function enviar(metodo: string, ruta: string, cuerpo: unknown, cabeceras: Record<string, string>): Promise<Respuesta> {
  if (MODO_MOCK) {
    const { solicitudMock } = await import('./mock')
    return solicitudMock(metodo, ruta, cuerpo, cabeceras)
  }
  const res = await fetch(`${API_URL}/api${ruta}`, {
    method: metodo,
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...cabeceras },
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
  })
  return { status: res.status, cuerpo: await res.json().catch(() => null) }
}

async function pedir<T>(metodo: string, ruta: string, cuerpo?: unknown, cabeceras: Record<string, string> = {}): Promise<T> {
  const r = await enviar(metodo, ruta, cuerpo, cabeceras)
  if (r.status < 200 || r.status >= 300) throw new ApiError(r.status, r.cuerpo as ErrorApi | null)
  return r.cuerpo as T
}

export interface ManejadoresFlujo {
  /** El flujo quedó abierto. */
  alAbrir: () => void
  /** Fallo; `cerrado` = el navegador ya no reintentará solo. */
  alFallar: (cerrado: boolean) => void
  /** Evento comanda.creada o comanda.estado (el dato es la comanda completa). */
  alComanda: (c: Comanda) => void
}

/** SSE de comandas del área. Devuelve la función que lo cierra. */
export function abrirFlujoComandas(area: Area, h: ManejadoresFlujo): () => void {
  if (MODO_MOCK) {
    let cerrar = () => {}
    let cancelado = false
    void import('./mock').then(({ flujoMock }) => {
      if (!cancelado) cerrar = flujoMock(area, h)
    })
    return () => {
      cancelado = true
      cerrar()
    }
  }
  const es = new EventSource(`${API_URL}/api/comandas/stream?area=${area}`, { withCredentials: true })
  es.onopen = () => h.alAbrir()
  es.onerror = () => h.alFallar(es.readyState === EventSource.CLOSED)
  const alMensaje = (e: Event) => {
    try {
      h.alComanda(JSON.parse((e as MessageEvent<string>).data) as Comanda)
    } catch {
      /* dato mal formado: se ignora, el sondeo o la próxima consulta lo corrige */
    }
  }
  es.addEventListener('comanda.creada', alMensaje)
  es.addEventListener('comanda.estado', alMensaje)
  return () => es.close()
}

export const api = {
  salud: () => pedir<Salud>('GET', '/health'),
  menu: () => pedir<Producto[]>('GET', '/menu'),
  crearPedido: (p: NuevoPedido, idempotencyKey: string) =>
    pedir<Pedido>('POST', '/pedidos', p, { 'Idempotency-Key': idempotencyKey }),
  /** Pedidos recientes (más nuevo primero). Ruta añadida al contrato: ver progress/F03-F05-web.md. */
  pedidosRecientes: (limite = 20) => pedir<Pedido[]>('GET', `/pedidos?limite=${limite}`),
  comandas: (area: Area) => pedir<Comanda[]>('GET', `/comandas?area=${area}`),
  cambiarEstado: (id: number, estado: EstadoComanda) => pedir<Comanda>('PATCH', `/comandas/${id}`, { estado }),
}
