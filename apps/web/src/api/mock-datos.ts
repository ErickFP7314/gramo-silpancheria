// Datos del paquete oficial para el simulador (data/oficial/02, 03 y 05) y el cálculo de costos.
// Todo en strings decimales: sin number para dinero (regla 1 de AGENTS.md).
import type { CostoProducto, Movimiento, Saldo } from './client'
import { comparar, multiplicarDec, porcentaje, redondear, restar, sumar } from '../lib/decimal'

export interface InsumoDef {
  id: string
  nombre: string
  unidad: 'g' | 'ml' | 'unid'
  proveedor_id: string
  proveedor: string
  precio: string // Bs por unidad base (g, ml, unid)
  minimo: string
  stock: string // saldo inicial
}

export const INSUMOS: InsumoDef[] = [
  { id: 'INS-01', nombre: 'Carne de res (filete para apanar)', unidad: 'g', proveedor_id: 'PROV-01', proveedor: 'Frigorífico del Valle', precio: '0.0480', minimo: '1500', stock: '2500' },
  { id: 'INS-02', nombre: 'Arroz blanco', unidad: 'g', proveedor_id: 'PROV-02', proveedor: 'Abarrotes Central', precio: '0.0080', minimo: '2000', stock: '5000' },
  { id: 'INS-03', nombre: 'Papa blanca', unidad: 'g', proveedor_id: 'PROV-03', proveedor: 'Agrícola Quillacollo', precio: '0.0060', minimo: '2500', stock: '6000' },
  { id: 'INS-04', nombre: 'Huevo fresco de granja', unidad: 'unid', proveedor_id: 'PROV-04', proveedor: 'Avícola Tunari', precio: '0.9000', minimo: '24', stock: '60' },
  { id: 'INS-05', nombre: 'Pan molido (para apanar)', unidad: 'g', proveedor_id: 'PROV-05', proveedor: 'Panadería La Espiga', precio: '0.0140', minimo: '800', stock: '2000' },
  { id: 'INS-06', nombre: 'Pan marraqueta / redondo grande', unidad: 'unid', proveedor_id: 'PROV-05', proveedor: 'Panadería La Espiga', precio: '1.2000', minimo: '12', stock: '30' },
  { id: 'INS-07', nombre: 'Tomate fresco (para sarza)', unidad: 'g', proveedor_id: 'PROV-03', proveedor: 'Agrícola Quillacollo', precio: '0.0080', minimo: '1000', stock: '2500' },
  { id: 'INS-08', nombre: 'Cebolla roja (para sarza)', unidad: 'g', proveedor_id: 'PROV-03', proveedor: 'Agrícola Quillacollo', precio: '0.0070', minimo: '800', stock: '2000' },
  { id: 'INS-09', nombre: 'Locoto fresco (para sarza)', unidad: 'g', proveedor_id: 'PROV-03', proveedor: 'Agrícola Quillacollo', precio: '0.0150', minimo: '200', stock: '600' },
  { id: 'INS-10', nombre: 'Aceite vegetal de fritura', unidad: 'ml', proveedor_id: 'PROV-02', proveedor: 'Abarrotes Central', precio: '0.0160', minimo: '1500', stock: '4000' },
  { id: 'INS-11', nombre: 'Naranja fresca para jugo', unidad: 'g', proveedor_id: 'PROV-06', proveedor: 'Frutas del Trópico', precio: '0.0072', minimo: '2000', stock: '3500' },
  { id: 'INS-12', nombre: 'Soda / Gaseosa botella 500 ml', unidad: 'unid', proveedor_id: 'PROV-07', proveedor: 'Embotelladora Boliviana', precio: '4.5000', minimo: '20', stock: '48' },
  { id: 'INS-13', nombre: 'Envase desechable (solo para llevar)', unidad: 'unid', proveedor_id: 'PROV-08', proveedor: 'EcoEmpaques SRL', precio: '0.8000', minimo: '30', stock: '100' },
]

export const INSUMO_ENVASE = 'INS-13'

/** producto -> [insumo, cantidad] (data/oficial/02_recetas.csv). El envase no está en la receta. */
export const RECETAS: Record<string, [string, string][]> = {
  'PROD-01': [['INS-01', '140'], ['INS-02', '120'], ['INS-03', '180'], ['INS-04', '1'], ['INS-05', '30'], ['INS-07', '50'], ['INS-08', '30'], ['INS-09', '10'], ['INS-10', '35']],
  'PROD-02': [['INS-01', '200'], ['INS-02', '120'], ['INS-03', '180'], ['INS-04', '2'], ['INS-05', '40'], ['INS-07', '50'], ['INS-08', '30'], ['INS-09', '10'], ['INS-10', '40']],
  'PROD-03': [['INS-06', '1'], ['INS-01', '110'], ['INS-02', '60'], ['INS-03', '80'], ['INS-04', '1'], ['INS-05', '25'], ['INS-07', '30'], ['INS-08', '20'], ['INS-09', '5'], ['INS-10', '25']],
  'PROD-04': [['INS-11', '500']],
  'PROD-05': [['INS-12', '1']],
}

export const insumoPorId = (id: string): InsumoDef | undefined => INSUMOS.find((i) => i.id === id)

export type Precios = Record<string, string>

export const preciosIniciales = (): Precios => Object.fromEntries(INSUMOS.map((i) => [i.id, i.precio]))
export const stockInicial = (): Record<string, string> => Object.fromEntries(INSUMOS.map((i) => [i.id, i.stock]))

export interface Resultado {
  costo: string // exacto
  margen: string // % con 1 decimal
}

export function costoReceta(productoId: string, precios: Precios): string {
  return (RECETAS[productoId] ?? []).reduce((acc, [ins, cant]) => sumar(acc, multiplicarDec(cant, precios[ins] ?? '0')), '0')
}

export function calcular(productoId: string, precioVenta: string, precios: Precios): Resultado {
  const costo = costoReceta(productoId, precios)
  return { costo, margen: porcentaje(restar(precioVenta, costo), precioVenta, 1) }
}

export function insumosDe(productoId: string, precios: Precios): CostoProducto['insumos'] {
  return (RECETAS[productoId] ?? []).map(([ins, cant]) => {
    const d = insumoPorId(ins)!
    return {
      insumo_id: ins,
      nombre: d.nombre,
      cantidad: cant,
      unidad: d.unidad,
      costo: redondear(multiplicarDec(cant, precios[ins] ?? '0'), 4),
    }
  })
}

export function saldosDe(stock: Record<string, string>): Saldo[] {
  return INSUMOS.map((i) => ({
    insumo_id: i.id,
    nombre: i.nombre,
    unidad: i.unidad,
    cantidad: stock[i.id] ?? i.stock,
    minimo: i.minimo,
    bajo_minimo: comparar(stock[i.id] ?? i.stock, i.minimo) < 0,
  }))
}

export function kardexInicial(inicio: string): Movimiento[] {
  return INSUMOS.map((i, n) => ({
    id: n + 1,
    insumo_id: i.id,
    tipo: 'saldo_inicial',
    cantidad: i.stock,
    saldo: i.stock,
    referencia: null,
    creado_en: inicio,
  }))
}
