import { useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { ChevronDown, FlaskConical, TriangleAlert } from 'lucide-react'
import type { CostoProducto, Saldo } from '../api/client'
import { esNegativo, restar, comparar } from '../lib/decimal'
import { useFormato } from '../lib/useFormato'
import { Platito } from './Platito'
import { Foto } from './Foto'

export function Tarjeta({ titulo, sub, children, id }: { titulo: string; sub?: string; children: ReactNode; id?: string }) {
  return (
    <section aria-labelledby={id} className="rounded-[20px] bg-blanco p-4 shadow-[var(--sombra-ticket)] lg:p-5">
      <h2 id={id} className="m-0 mb-3 flex flex-wrap items-baseline gap-x-2 text-[17px] font-extrabold">
        {titulo}
        {sub && <small className="text-[13px] font-semibold text-tinta-2">{sub}</small>}
      </h2>
      {children}
    </section>
  )
}

/** Chip de datos sintéticos (regla 4 de AGENTS.md). */
export function ChipSintetico({ clave = 'sintetico.ejemplo' }: { clave?: string }) {
  const { t } = useTranslation()
  return (
    <span
      data-testid="chip-sintetico"
      className="inline-flex items-center gap-1.5 rounded-full border border-dashed border-trazo-sintetico bg-esmalte px-2.5 py-1 text-[12.5px] font-bold text-tinta-2"
    >
      <FlaskConical size={14} aria-hidden="true" />
      {t(clave)}
    </span>
  )
}

export function Chip({ children, clase, testid }: { children: ReactNode; clase: string; testid?: string }) {
  return (
    <span data-testid={testid} className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[12.5px] font-bold ${clase}`}>
      {children}
    </span>
  )
}

export function ChipBajoMinimo() {
  const { t } = useTranslation()
  return (
    <Chip clase="bg-locoto-cl text-locoto-texto" testid="chip-bajo-minimo">
      <TriangleAlert size={14} aria-hidden="true" />
      {t('inventario.bajoMinimo')}
    </Chip>
  )
}

/** Diferencia de margen en puntos: locoto si baja, verde si sube, neutro si no cambia. */
export function ChipDelta({ antes, despues }: { antes: string; despues: string }) {
  const { t } = useTranslation()
  const f = useFormato()
  const delta = restar(despues, antes)
  const cero = comparar(delta, '0') === 0
  const clase = cero ? 'bg-esmalte-2 text-tinta-2' : esNegativo(delta) ? 'bg-locoto-cl text-locoto-texto' : 'bg-verde-cl text-verde-texto'
  const texto = `${cero ? '' : esNegativo(delta) ? '' : '+'}${f.num(delta, 1)} ${t('costos.pts')}`
  return (
    <Chip clase={clase} testid="chip-delta">
      {texto}
    </Chip>
  )
}

/** Fila de margen: platito + nombre y costos + margen + chip. */
/** `platito`: el aro de margen. El Resumen lo oculta (lista compacta); Costos lo muestra. */
export function FilaMargen({ p, detalle = false, platito = true }: { p: CostoProducto; detalle?: boolean; platito?: boolean }) {
  const { t } = useTranslation()
  const f = useFormato()
  const [abierta, setAbierta] = useState(false)
  const cambio = p.margen_antes !== undefined && p.costo_antes !== undefined && comparar(p.costo_antes, p.costo) !== 0
  return (
    <li data-testid={`margen-${p.producto_id}`} className="border-t border-linea first:border-t-0">
      <div
        className={`grid items-center gap-x-3 gap-y-1 py-3 ${
          platito ? 'grid-cols-[54px_1fr_auto] sm:grid-cols-[54px_1fr_auto_auto]' : 'grid-cols-[1fr_auto] sm:grid-cols-[1fr_auto_auto]'
        }`}
      >
        {platito && <Platito margen={p.margen} insumos={p.insumos} />}
        <div className="flex min-w-0 items-center gap-2.5">
          <Foto id={p.producto_id} size={32} />
          <div className="min-w-0">
          <b className="block leading-tight">{p.nombre}</b>
          <span className="text-[13px] text-tinta-2">
            {f.num(p.precio)} · {t('costos.costo')}{' '}
            {cambio ? (
              <span data-testid={`costo-${p.producto_id}`}>
                {f.num(p.costo_antes!)} → <b className="text-tinta">{f.num(p.costo)}</b>
              </span>
            ) : (
              <span data-testid={`costo-${p.producto_id}`}>{f.num(p.costo)}</span>
            )}
          </span>
          </div>
        </div>
        <b data-testid={`margen-valor-${p.producto_id}`} className="letrero text-[17px]">
          {f.pct(p.margen)}
        </b>
        <span className={`${platito ? 'col-start-2' : 'col-start-1'} sm:col-start-auto`}>
          {cambio && <ChipDelta antes={p.margen_antes!} despues={p.margen} />}
        </span>
      </div>
      {detalle && p.insumos && p.insumos.length > 0 && (
        <div className="pb-3 pl-[66px]">
          <button
            type="button"
            aria-expanded={abierta}
            onClick={() => setAbierta((v) => !v)}
            className="inline-flex min-h-11 items-center gap-1.5 rounded-full px-2 text-[13.5px] font-bold text-acento-texto"
          >
            <ChevronDown size={16} aria-hidden="true" className={abierta ? 'rotate-180' : ''} />
            {t('costos.verReceta')}
          </button>
          {abierta && (
            <ul className="m-0 grid list-none gap-1 p-0 text-[13.5px]">
              {p.insumos.map((i) => (
                <li key={i.insumo_id} className="flex justify-between gap-3">
                  <span>
                    {i.nombre} · {f.cant(i.cantidad, i.unidad)}
                  </span>
                  <span className="font-bold">{f.bs(i.costo)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </li>
  )
}

/** Riel de stock: pastilla de 12 px; relleno = cantidad / escala; marcador de 2 px en el mínimo. */
export function RielStock({ s }: { s: Saldo }) {
  const { t } = useTranslation()
  const f = useFormato()
  const cantidad = Number(s.cantidad) // solo geometría
  const minimo = Number(s.minimo)
  const escala = Math.max(cantidad, minimo * 2, 1)
  const relleno = Math.min(100, (cantidad / escala) * 100)
  const marcador = (minimo / escala) * 100
  return (
    <div data-testid={`riel-${s.insumo_id}`} data-bajo={s.bajo_minimo ? 'si' : 'no'}>
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
        <b className="flex flex-wrap items-center gap-2 leading-tight">
          <Foto id={s.insumo_id} size={30} anillo={s.bajo_minimo ? 'var(--locoto)' : 'var(--linea)'} />
          {s.nombre}
          {s.bajo_minimo && <ChipBajoMinimo />}
        </b>
        <span className="letrero text-[15px]">
          {f.num(s.cantidad, 0)}{' '}
          <small className="font-normal font-[family-name:var(--font-texto)] text-[12.5px] text-tinta-2">
            / {t('inventario.min', { valor: f.cant(s.minimo, s.unidad) })}
          </small>
        </span>
      </div>
      <div
        role="img"
        aria-label={`${s.nombre}: ${f.cant(s.cantidad, s.unidad)}, ${t('inventario.min', { valor: f.cant(s.minimo, s.unidad) })}`}
        className="relative mt-1.5 h-3 rounded-full bg-esmalte-2"
      >
        <i
          className="absolute inset-y-0 left-0 rounded-full"
          style={{ width: `${relleno}%`, background: s.bajo_minimo ? 'var(--locoto)' : 'var(--cobalto)' }}
        />
        <b aria-hidden="true" className="absolute -top-0.5 -bottom-0.5 w-0.5 bg-tinta" style={{ left: `${marcador}%` }} />
      </div>
    </div>
  )
}
