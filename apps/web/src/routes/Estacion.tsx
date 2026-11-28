import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Box, Clock, Radio, RefreshCw, ShoppingBag, WifiOff } from 'lucide-react'
import { api, type Area, type Comanda, type EstadoComanda } from '../api/client'
import { Logo } from '../components/Logo'
import { Controles } from '../components/Shells'
import { EmptyState } from '../components/EmptyState'
import { EstadoChip } from '../components/EstadoChip'
import { minutosDesde, useAhora, useComandas, type ModoConexion } from '../lib/useComandas'
import { Foto } from '../components/Foto'

const COLUMNAS = ['pendiente', 'en_preparacion', 'listo'] as const
type Columna = (typeof COLUMNAS)[number]

const SIGUIENTE: Record<Columna, { estado: EstadoComanda; texto: string; clase: string }> = {
  pendiente: { estado: 'en_preparacion', texto: 'estacion.empezar', clase: 'bg-cobalto text-sobre-relleno hover:bg-cobalto-osc' },
  en_preparacion: { estado: 'listo', texto: 'estacion.marcarListo', clase: 'bg-verde text-sobre-relleno' },
  listo: { estado: 'entregado', texto: 'estacion.entregado', clase: 'bg-esmalte-2 text-tinta hover:bg-cobalto-hover' },
}

function Conexion({ modo, error }: { modo: ModoConexion; error: boolean }) {
  const { t } = useTranslation()
  const [clave, Icono, clase] = error
    ? (['estacion.sinConexion', WifiOff, 'bg-locoto-cl text-locoto-texto'] as const)
    : modo === 'vivo'
      ? (['estacion.vivo', Radio, 'bg-verde-cl text-verde-texto'] as const)
      : modo === 'sondeo'
        ? (['estacion.sondeo', RefreshCw, 'bg-yema-cl text-yema-texto'] as const)
        : (['estacion.conectando', RefreshCw, 'bg-esmalte-2 text-tinta-2'] as const)
  return (
    <span
      role="status"
      data-testid="conexion"
      data-modo={error ? 'error' : modo}
      aria-label={`${t('estacion.conexion')}: ${t(clave)}`}
      className={`inline-flex min-h-11 items-center gap-2 rounded-full px-3.5 text-sm font-bold ${clase}`}
    >
      <Icono size={16} aria-hidden="true" />
      {t(clave)}
    </span>
  )
}

function Tarjeta({ c, ahora, onAvanzar, ocupada }: { c: Comanda; ahora: number; onAvanzar: () => void; ocupada: boolean }) {
  const { t } = useTranslation()
  const sig = SIGUIENTE[c.estado as Columna]
  const min = minutosDesde(c.creado_en, ahora)
  const llevar = c.modalidad === 'llevar'
  return (
    <li
      data-testid={`comanda-${c.id}`}
      data-pedido={c.pedido_id}
      className="flex flex-col gap-3 rounded-[22px] bg-blanco p-4 shadow-[var(--sombra-ticket)]"
    >
      <div className="flex items-center justify-between gap-2">
        <b className="letrero text-[30px] leading-none">#{c.pedido_id}</b>
        <EstadoChip estado={c.estado} />
      </div>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-[15px] font-semibold text-tinta-2">
        {llevar ? (
          <span data-testid="insignia-llevar" className="inline-flex items-center gap-1.5 rounded-full bg-cobalto px-2.5 py-1 text-[13px] font-bold text-sobre-relleno">
            <ShoppingBag size={15} aria-hidden="true" />
            {t('estacion.llevar')}
          </span>
        ) : (
          <span className="font-bold text-tinta">{t('mesero.mesaN', { n: c.mesa })}</span>
        )}
        <span className="inline-flex items-center gap-1.5">
          <Clock size={16} aria-hidden="true" />
          {min < 1 ? t('tiempo.ahora') : t('tiempo.hace', { n: min })}
        </span>
      </div>
      <ul className="m-0 grid list-none gap-0 p-0">
        {c.items.map((it) => (
          <li key={it.producto_id} className="flex items-center gap-3 border-t border-linea py-2 text-[20px] leading-tight font-bold">
            <b className="letrero grid size-14 shrink-0 place-items-center rounded-full bg-esmalte text-[26px] shadow-[inset_0_0_0_4px_var(--cobalto)]">
              {it.cantidad}
            </b>
            <Foto id={it.producto_id} size={44} />
            {it.nombre}
          </li>
        ))}
      </ul>
      {c.envases > 0 && (
        <span data-testid="envases" className="flex items-center gap-2 rounded-[12px] bg-yema-cl px-3 py-2 text-[16px] font-bold text-yema-texto">
          <Box size={18} aria-hidden="true" />
          {t('mesero.envases', { count: c.envases })}
        </span>
      )}
      {sig && (
        <button
          type="button"
          data-testid={`accion-${c.id}`}
          disabled={ocupada}
          aria-label={t('estacion.accion', { accion: t(sig.texto), id: c.pedido_id })}
          onClick={onAvanzar}
          className={`pastilla mt-auto min-h-14 text-[17px] disabled:opacity-60 ${sig.clase}`}
        >
          {t(sig.texto)}
        </button>
      )}
    </li>
  )
}

/** Cocina y barra comparten diseño de estación; cambia el área. */
export default function Estacion({ area }: { area: Area }) {
  const { t } = useTranslation()
  const qc = useQueryClient()
  const ahora = useAhora()
  const { data, isLoading, isError, refetch, modo, clave } = useComandas(area)

  const avanzar = useMutation({
    mutationFn: ({ id, estado }: { id: number; estado: EstadoComanda }) => api.cambiarEstado(id, estado),
    onSuccess: (c) =>
      qc.setQueryData<Comanda[]>(clave, (l) => {
        const resto = (l ?? []).filter((x) => x.id !== c.id)
        return c.estado === 'entregado' ? resto : [...resto, c]
      }),
    onSettled: () => void qc.invalidateQueries({ queryKey: clave }),
  })

  const comandas = [...(data ?? [])].sort((a, b) => a.creado_en.localeCompare(b.creado_en) || a.id - b.id)
  const sinDatos = data === undefined

  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-linea bg-blanco px-4 py-3">
        <Link to="/" aria-label={t('nav.inicio')} className="rounded-full">
          <Logo />
        </Link>
        <h1 className="letrero m-0 text-[22px] leading-none">{t(area === 'cocina' ? 'estacion.tituloCocina' : 'estacion.tituloBarra')}</h1>
        <span data-testid="activos" className="pastilla min-h-11 bg-cobalto px-3.5 text-sm text-sobre-relleno">
          {t('estacion.activos')} {comandas.length}
        </span>
        <Conexion modo={modo} error={isError && sinDatos} />
        <div className="ml-auto">
          <Controles />
        </div>
      </header>
      <main className="flex-1 p-4">
        {avanzar.isError && (
          <p role="alert" className="m-0 mb-3 rounded-[12px] bg-locoto-cl px-3 py-2 text-[14px] font-semibold text-locoto-texto">
            {t('estacion.errorEstado')}
          </p>
        )}
        {isLoading && (
          <p role="status" className="m-0 p-6 text-center text-[16px] font-semibold text-tinta-2">
            {t('estacion.cargando')}
          </p>
        )}
        {isError && sinDatos && (
          <div role="alert" className="grid justify-items-center gap-3 rounded-[20px] bg-locoto-cl p-6 text-center text-locoto-texto">
            <p className="m-0 font-semibold">{t('estacion.errorCarga')}</p>
            <button type="button" onClick={() => void refetch()} className="pastilla bg-cobalto text-sobre-relleno">
              {t('estacion.reintentar')}
            </button>
          </div>
        )}
        {!sinDatos && comandas.length === 0 && <EmptyState mensaje={t(`vacio.${area}`)} />}
        {comandas.length > 0 && (
          <div className="grid items-start gap-4 lg:grid-cols-3">
            {COLUMNAS.map((col) => {
              const lista = comandas.filter((c) => c.estado === col)
              return (
                <section key={col} data-testid={`columna-${col}`} aria-labelledby={`col-${col}`} className="grid content-start gap-3">
                  <h2 id={`col-${col}`} className="letrero m-0 flex items-center justify-between text-[17px]">
                    {t(`estado.${col}`)}
                    <span className="rounded-full bg-esmalte-2 px-3 py-1 text-[15px]">{lista.length}</span>
                  </h2>
                  {lista.length === 0 && (
                    <p className="m-0 rounded-[18px] border-2 border-dashed border-linea p-6 text-center text-[15px] font-semibold text-tinta-2">
                      {t('estacion.columnaVacia')}
                    </p>
                  )}
                  <ul className="m-0 grid list-none gap-3 p-0">
                    {lista.map((c) => (
                      <Tarjeta
                        key={c.id}
                        c={c}
                        ahora={ahora}
                        ocupada={avanzar.isPending && avanzar.variables?.id === c.id}
                        onAvanzar={() => avanzar.mutate({ id: c.id, estado: SIGUIENTE[col].estado })}
                      />
                    ))}
                  </ul>
                </section>
              )
            })}
          </div>
        )}
      </main>
    </div>
  )
}
