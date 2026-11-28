// Cliente de API tipado (stub, aún sin conectar a pantallas). Contrato: docs/agents/api-y-contratos.md
// Montos y cantidades viajan como string decimal ("12.52"), nunca como number.

export const API_URL: string = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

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
  id: number
  nombre: string // nombre del menú: nunca se traduce
  precio: Decimal
  area: Area
}

export interface ItemPedido {
  producto_id: number
  cantidad: number
}

export interface NuevoPedido {
  modalidad: Modalidad
  mesa?: number
  items: ItemPedido[]
}

export interface Pedido {
  id: number
  total: Decimal
  modalidad: Modalidad
  mesa?: number
}

export interface Comanda {
  id: number
  pedido_id: number
  area: Area
  estado: EstadoComanda
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public cuerpo: ErrorApi | null,
  ) {
    super(cuerpo?.error.mensaje ?? `HTTP ${status}`)
  }
}

async function pedir<T>(ruta: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_URL}/api${ruta}`, {
    credentials: 'include',
    ...init,
    headers: { 'Content-Type': 'application/json', ...init.headers },
  })
  if (!res.ok) throw new ApiError(res.status, (await res.json().catch(() => null)) as ErrorApi | null)
  return (await res.json()) as T
}

export const api = {
  salud: () => pedir<Salud>('/health'),
  menu: () => pedir<Producto[]>('/menu'),
  crearPedido: (p: NuevoPedido, idempotencyKey: string) =>
    pedir<Pedido>('/pedidos', { method: 'POST', body: JSON.stringify(p), headers: { 'Idempotency-Key': idempotencyKey } }),
  comandas: (area: Area) => pedir<Comanda[]>(`/comandas?area=${area}`),
  cambiarEstado: (id: number, estado: EstadoComanda) =>
    pedir<Comanda>(`/comandas/${id}`, { method: 'PATCH', body: JSON.stringify({ estado }) }),
  /** SSE de comandas; el cliente reconecta solo y cae a consulta cada 2 s (F05). */
  streamComandas: (area: Area) => new EventSource(`${API_URL}/api/comandas/stream?area=${area}`, { withCredentials: true }),
}
