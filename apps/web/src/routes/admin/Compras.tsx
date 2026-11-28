import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Check, Pencil, Sparkles, X } from 'lucide-react'
import {
  ApiError,
  api,
  type AccionDecision,
  type CompraSugerida,
  type CostoProducto,
  type EstadoRecomendacion,
  type Recomendacion,
} from '../../api/client'
import { Chip, ChipSintetico, Tarjeta } from '../../components/AdminPiezas'
import { Platito } from '../../components/Platito'
import { comparar } from '../../lib/decimal'
import { useCostos, useRecomendaciones } from '../../lib/useAdmin'
import { useFormato } from '../../lib/useFormato'

const ESTILO_ESTADO: Record<EstadoRecomendacion, string> = {
  propuesta: 'bg-yema-cl text-yema-texto',
  aprobada: 'bg-verde-cl text-verde-texto',
  editada: 'bg-cobalto-cl text-cobalto-texto',
  rechazada: 'bg-locoto-cl text-locoto-texto',
}

function ChipEstado({ estado }: { estado: EstadoRecomendacion }) {
  const { t } = useTranslation()
  return (
    <Chip clase={ESTILO_ESTADO[estado]} testid="estado-recomendacion">
      {t(`recomendacion.estado.${estado}`)}
    </Chip>
  )
}

/** Producto al que se refieren las opciones de precio. */
function productoDe(costos: CostoProducto[] | undefined, insumo: string, precioActual?: string): CostoProducto | undefined {
  // El contrato no trae el producto de las opciones de precio: la primera opción es el precio vigente.
  const vigente = precioActual ? costos?.find((p) => comparar(p.precio, precioActual) === 0 && p.insumos?.some((i) => i.insumo_id === insumo)) : undefined
  if (vigente) return vigente
  let mejor: CostoProducto | undefined
  let mayor = '0'
  for (const p of costos ?? []) {
    const i = p.insumos?.find((x) => x.insumo_id === insumo)
    if (i && comparar(i.costo, mayor) > 0) {
      mayor = i.costo
      mejor = p
    }
  }
  return mejor
}

function Detalle({ r }: { r: Recomendacion }) {
  const { t } = useTranslation()
  const f = useFormato()
  const qc = useQueryClient()
  const costos = useCostos()
  const sugerida = useQuery({
    queryKey: ['compra-sugerida', r.insumo_id],
    queryFn: () => api.compraSugerida(r.insumo_id),
    enabled: !r.compra,
  })
  const compra: CompraSugerida | undefined = r.compra ?? sugerida.data
  const unidad = compra?.unidad ?? 'g'
  const [modo, setModo] = useState<AccionDecision | null>(null)
  const [cantidad, setCantidad] = useState('')
  const [invalida, setInvalida] = useState(false)

  const decidir = useMutation({
    mutationFn: (v: { accion: AccionDecision; cambios?: { cantidad: string } }) => api.decidir(r.id, v.accion, v.cambios),
    onSuccess: () => {
      setModo(null)
      void qc.invalidateQueries({ queryKey: ['recomendaciones'] })
    },
  })

  const abrir = (m: AccionDecision) => {
    decidir.reset()
    setInvalida(false)
    if (m === 'editar') setCantidad(compra?.ia.cantidad ?? '')
    setModo(m)
  }

  const confirmar = () => {
    if (modo === 'editar') {
      const q = cantidad.trim().replace(',', '.')
      if (!/^\d+(\.\d+)?$/.test(q) || comparar(q, '0') <= 0) {
        setInvalida(true)
        return
      }
      decidir.mutate({ accion: 'editar', cambios: { cantidad: q } })
    } else if (modo) decidir.mutate({ accion: modo })
  }

  const producto = productoDe(costos.data, r.insumo_id, compra?.precios[0]?.precio)
  const sintetico = compra?.origen === 'sintetico'
  const abierta = r.estado === 'propuesta'
  const conflicto = decidir.error instanceof ApiError && decidir.error.status === 409
  const quien = r.decidida_por ?? t('recomendacion.desconocido')

  return (
    <article data-testid={`recomendacion-${r.id}`} data-estado={r.estado} className="flex flex-col gap-4">
      <header className="flex flex-wrap items-center gap-2">
        <h2 className="m-0 mr-1 text-[19px] font-extrabold">{t('recomendacion.comprar', { nombre: r.nombre })}</h2>
        <ChipEstado estado={r.estado} />
        {sintetico && <ChipSintetico />}
      </header>

      {!compra ? (
        <p className="m-0 text-tinta-2">{sugerida.isError ? t('admin.errorCarga') : t('admin.cargando')}</p>
      ) : (
        <>
          <div className="grid gap-2.5 sm:grid-cols-2">
            <div data-testid="tile-regla" className="rounded-[18px] bg-esmalte p-3.5">
              <p className="m-0 text-[12.5px] font-bold text-tinta-2">{t('recomendacion.regla')}</p>
              <p className="letrero m-0 mt-1 text-[26px]">
                {f.num(compra.regla.cantidad, 0)} <small className="text-[15px]">{unidad}</small>
              </p>
              <p className="m-0 text-[14px] font-semibold">{f.bs(compra.regla.costo)}</p>
              <p className="m-0 mt-1.5 text-[13.5px] font-bold text-tinta-2">{compra.regla.explicacion_corta}</p>
            </div>
            <div data-testid="tile-gramo" className="rounded-[18px] bg-cobalto p-3.5 text-sobre-relleno">
              <p className="m-0 text-[12.5px] font-bold text-sobre-cobalto-2">{t('recomendacion.gramo')}</p>
              <p className="letrero m-0 mt-1 text-[26px]">
                {f.num(compra.ia.cantidad, 0)} <small className="text-[15px]">{unidad}</small>
              </p>
              <p className="m-0 text-[14px] font-semibold">{f.bs(compra.ia.costo)}</p>
              <p className="m-0 mt-1.5 text-[13.5px] font-bold">
                {t('recomendacion.pronostico', { cantidad: f.cant(compra.ia.pronostico, unidad), dias: compra.ia.vida_util_dias })}
              </p>
            </div>
          </div>

          <section aria-label={t('recomendacion.explicacion')} className="grid gap-2">
            <p data-testid="explicacion" className="m-0 text-[14.5px] leading-relaxed">
              {r.explicacion || t('recomendacion.sinExplicacion')}
            </p>
            <div className="flex flex-wrap items-center gap-2 text-[12.5px] text-tinta-2">
              <Chip clase="bg-esmalte-2 text-tinta-2" testid="fuente-explicacion">
                {t(`recomendacion.fuente.${r.explicacion_fuente}`, { defaultValue: r.explicacion_fuente })}
              </Chip>
              <span>{t('recomendacion.leyenda')}</span>
              {sintetico && <span>{t('recomendacion.leyendaSintetica')}</span>}
            </div>
          </section>

          {compra.precios.length > 0 && (
            <section aria-labelledby={`precios-${r.id}`} className="grid gap-2">
              <h3 id={`precios-${r.id}`} className="m-0 text-[15px] font-extrabold">
                {producto ? t('recomendacion.precioDe', { nombre: producto.nombre }) : t('recomendacion.opcionesPrecio')}
              </h3>
              <ul className="m-0 grid list-none gap-2 p-0">
                {compra.precios.map((o) => {
                  const sugerida = o.etiqueta === 'recupera_margen'
                  return (
                    <li
                      key={o.precio}
                      data-testid={`opcion-precio-${o.precio}`}
                      className={`grid grid-cols-[54px_1fr_auto] items-center gap-3 rounded-[18px] p-3 ${sugerida ? 'bg-verde-cl shadow-[inset_0_0_0_2px_var(--verde)]' : 'bg-esmalte'}`}
                    >
                      <Platito margen={o.margen} insumos={producto?.insumos} />
                      <div>
                        <b className="letrero text-[20px]">{f.bs(o.precio)}</b>
                        <p className="m-0 text-[13px] text-tinta-2">
                          {t('recomendacion.margen', { valor: f.pct(o.margen) })}
                        </p>
                      </div>
                      <Chip clase={sugerida ? 'bg-verde text-sobre-relleno' : 'bg-esmalte-2 text-tinta-2'}>
                        {t(`recomendacion.etiqueta.${o.etiqueta}`, { defaultValue: o.etiqueta })}
                      </Chip>
                    </li>
                  )
                })}
              </ul>
              <p className="m-0 text-[13px] text-tinta-2">{t('recomendacion.notaPrecio')}</p>
            </section>
          )}
        </>
      )}

      {abierta ? (
        <div className="grid gap-3 border-t border-linea pt-3">
          <div className="flex flex-wrap gap-2">
            <button type="button" data-testid="btn-aprobar" disabled={!compra || decidir.isPending} onClick={() => abrir('aprobar')} className="pastilla bg-verde text-sobre-relleno disabled:opacity-60">
              <Check size={18} aria-hidden="true" />
              {t('recomendacion.aprobar')}
            </button>
            <button type="button" data-testid="btn-editar" disabled={!compra || decidir.isPending} onClick={() => abrir('editar')} className="pastilla border-[1.5px] border-cobalto bg-blanco text-cobalto-texto disabled:opacity-60">
              <Pencil size={18} aria-hidden="true" />
              {t('recomendacion.editar')}
            </button>
            <button type="button" data-testid="btn-rechazar" disabled={!compra || decidir.isPending} onClick={() => abrir('rechazar')} className="pastilla border-[1.5px] border-locoto-borde bg-blanco text-locoto-texto disabled:opacity-60">
              <X size={18} aria-hidden="true" />
              {t('recomendacion.rechazar')}
            </button>
          </div>

          {modo && compra && (
            <div role="group" aria-label={t('recomendacion.confirmar')} data-testid="confirmacion" data-accion={modo} className="grid gap-3 rounded-[18px] bg-esmalte p-3.5 shadow-[inset_0_0_0_2px_var(--cobalto)]">
              <p className="m-0 font-bold">
                {modo === 'aprobar' && t('recomendacion.confirmaAprobar', { cantidad: f.cant(compra.ia.cantidad, unidad), nombre: r.nombre })}
                {modo === 'rechazar' && t('recomendacion.confirmaRechazar', { nombre: r.nombre })}
                {modo === 'editar' && t('recomendacion.confirmaEditar')}
              </p>
              {modo === 'editar' && (
                <label className="grid max-w-xs gap-1 text-[13px] font-semibold text-tinta-2">
                  {t('recomendacion.cantidadAprobada', { unidad })}
                  <input
                    data-testid="editar-cantidad"
                    inputMode="decimal"
                    value={cantidad}
                    aria-invalid={invalida}
                    onChange={(e) => setCantidad(e.target.value)}
                    className="min-h-11 rounded-[12px] border-[1.5px] border-linea bg-blanco px-3 text-[16px] text-tinta"
                  />
                  {invalida && <span className="font-bold text-locoto-texto">{t('recomendacion.cantidadInvalida')}</span>}
                </label>
              )}
              <p className="m-0 text-[13px] text-tinta-2">{t('recomendacion.notaHumano')}</p>
              <div className="flex flex-wrap gap-2">
                <button type="button" data-testid="btn-confirmar" disabled={decidir.isPending} onClick={confirmar} className="pastilla bg-cobalto text-sobre-relleno hover:bg-cobalto-osc disabled:opacity-60">
                  {decidir.isPending ? t('recomendacion.guardando') : t(`recomendacion.confirmar_${modo}`)}
                </button>
                <button type="button" data-testid="btn-cancelar" onClick={() => setModo(null)} className="pastilla bg-esmalte-2 text-tinta">
                  {t('recomendacion.cancelar')}
                </button>
              </div>
            </div>
          )}
          {decidir.isError && (
            <p role="alert" className="m-0 font-bold text-locoto-texto">
              {conflicto ? t('recomendacion.yaDecidida') : t('recomendacion.errorDecision')}
            </p>
          )}
        </div>
      ) : (
        r.resultado && (
          <p data-testid="resultado" className="m-0 rounded-[14px] bg-esmalte px-3.5 py-2.5 font-bold">
            {t('recomendacion.resultado', { cantidad: f.cant(r.resultado.cantidad, unidad), costo: f.bs(r.resultado.costo) })}
          </p>
        )
      )}

      <p data-testid="auditoria" className="m-0 text-[13px] text-tinta-2">
        {t('recomendacion.auditoriaPropuesta', { cuando: f.fecha(r.creada_en) })}
        {!abierta && r.decidida_en &&
          ` · ${t(`recomendacion.auditoria_${r.estado}`, { quien, cuando: f.fecha(r.decidida_en) })}`}
      </p>
    </article>
  )
}

export default function Compras() {
  const { t } = useTranslation()
  const f = useFormato()
  const qc = useQueryClient()
  const recs = useRecomendaciones()
  const [elegida, setElegida] = useState<number | null>(null)
  const lista = recs.data ?? []
  const actual = lista.find((r) => r.id === elegida) ?? lista.find((r) => r.estado === 'propuesta') ?? lista[0]

  const generar = useMutation({
    mutationFn: () => api.recomendar('manual'),
    onSuccess: (r) => {
      setElegida(r.id)
      void qc.invalidateQueries({ queryKey: ['recomendaciones'] })
    },
  })

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <h1 className="letrero m-0 text-[22px] leading-none">{t('admin.pestanas.compras')}</h1>
      <div className="grid gap-4 lg:grid-cols-[300px_1fr]">
        <Tarjeta titulo={t('recomendacion.bandeja')} id="t-bandeja">
          <button type="button" data-testid="btn-generar" disabled={generar.isPending} onClick={() => generar.mutate()} className="pastilla mb-3 w-full bg-cobalto text-sobre-relleno hover:bg-cobalto-osc disabled:opacity-60">
            <Sparkles size={18} aria-hidden="true" />
            {generar.isPending ? t('recomendacion.generando') : t('recomendacion.generar')}
          </button>
          {generar.isError && <p role="alert" className="m-0 mb-2 font-bold text-locoto-texto">{t('recomendacion.errorGenerar')}</p>}
          {recs.isError ? (
            <p role="alert" className="m-0 text-locoto-texto">{t('admin.errorCarga')}</p>
          ) : recs.data === undefined ? (
            <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
          ) : lista.length === 0 ? (
            <p className="m-0 text-tinta-2">{t('recomendacion.vacia')}</p>
          ) : (
            <ul data-testid="bandeja" className="m-0 grid list-none gap-2 p-0">
              {lista.map((r) => (
                <li key={r.id}>
                  <button
                    type="button"
                    data-testid={`bandeja-${r.id}`}
                    aria-pressed={actual?.id === r.id}
                    onClick={() => setElegida(r.id)}
                    className={`flex min-h-11 w-full flex-col items-start gap-1 rounded-[14px] px-3 py-2.5 text-left ${actual?.id === r.id ? 'bg-cobalto-cl shadow-[inset_0_0_0_2px_var(--cobalto)]' : 'bg-esmalte'}`}
                  >
                    <b>{t('recomendacion.comprar', { nombre: r.nombre })}</b>
                    <span className="flex flex-wrap items-center gap-2 text-[12.5px] text-tinta-2">
                      <ChipEstado estado={r.estado} />
                      {f.fecha(r.creada_en)}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </Tarjeta>

        <section aria-label={t('recomendacion.detalle')} className="rounded-[20px] bg-blanco p-4 shadow-[var(--sombra-ticket)] lg:p-5">
          {actual ? <Detalle key={actual.id + actual.estado} r={actual} /> : <p className="m-0 text-tinta-2">{t('recomendacion.vacia')}</p>}
        </section>
      </div>
    </div>
  )
}
