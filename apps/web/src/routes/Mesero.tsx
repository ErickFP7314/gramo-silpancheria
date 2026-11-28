import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Box, CheckCircle2, Flame, GlassWater, Minus, Plus, X } from 'lucide-react'
import type { Idioma } from '../i18n'
import { ApiError, api, type Modalidad, type Pedido, type Producto } from '../api/client'
import { Logo } from '../components/Logo'
import { Controles } from '../components/Shells'
import { EmptyState } from '../components/EmptyState'
import { EstadoChip } from '../components/EstadoChip'
import { conUnidad, formatearNumero } from '../lib/format'
import { multiplicar, sumar } from '../lib/decimal'
import { minutosDesde, useAhora } from '../lib/useComandas'

// Color del «platito» por producto: siempre un token de comida, nunca un hex.
const COLOR_PLATITO: Record<string, string> = {
  'PROD-01': 'var(--pan)',
  'PROD-02': 'var(--yema)',
  'PROD-03': 'var(--papa)',
  'PROD-04': 'var(--tomate)',
  'PROD-05': 'var(--cebolla)',
}
const COLORES_RESPALDO = ['var(--pan)', 'var(--papa)', 'var(--tomate)', 'var(--cebolla)', 'var(--yema)']

function nuevaClave(): string {
  const c = globalThis.crypto
  if (typeof c?.randomUUID === 'function') return c.randomUUID()
  return `k-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`
}

type Carrito = Record<string, number>

const botonRedondo =
  'grid size-11 shrink-0 place-items-center rounded-full transition-colors disabled:opacity-40'

export default function Mesero() {
  const { t, i18n } = useTranslation()
  const idioma = i18n.language as Idioma
  const qc = useQueryClient()
  const ahora = useAhora()
  const [modalidad, setModalidad] = useState<Modalidad>('mesa')
  const [mesa, setMesa] = useState(1)
  const [carrito, setCarrito] = useState<Carrito>({})
  const [aviso, setAviso] = useState<Pedido | null>(null)
  // Misma clave mientras el pedido no cambie: reintentar tras un fallo no lo duplica.
  const clave = useRef<{ firma: string; valor: string } | null>(null)

  const menu = useQuery({ queryKey: ['menu'], queryFn: api.menu, retry: 1 })
  const recientes = useQuery({
    queryKey: ['pedidos', 'recientes'],
    queryFn: () => api.pedidosRecientes(20),
    refetchInterval: 3000,
    retry: false,
  })

  const productos: Producto[] = menu.data ?? []
  const lineas = productos.filter((p) => (carrito[p.id] ?? 0) > 0)
  const total = lineas.reduce((acc, p) => sumar(acc, multiplicar(p.precio, carrito[p.id])), '0.00')
  const aCocina = lineas.filter((p) => p.area === 'cocina').reduce((n, p) => n + carrito[p.id], 0)
  const aBarra = lineas.filter((p) => p.area === 'barra').reduce((n, p) => n + carrito[p.id], 0)
  const envases = modalidad === 'llevar' ? aCocina : 0 // un envase por plato; las bebidas no
  const money = (v: string) => conUnidad(formatearNumero(v, idioma), 'Bs')

  const enviar = useMutation({
    mutationFn: () => {
      const cuerpo = {
        modalidad,
        ...(modalidad === 'mesa' ? { mesa } : {}),
        items: lineas.map((p) => ({ producto_id: p.id, cantidad: carrito[p.id] })),
      }
      const firma = JSON.stringify(cuerpo)
      if (clave.current?.firma !== firma) clave.current = { firma, valor: nuevaClave() }
      return api.crearPedido(cuerpo, clave.current.valor)
    },
    onSuccess: (pedido) => {
      setAviso(pedido)
      setCarrito({})
      clave.current = null
      void qc.invalidateQueries({ queryKey: ['pedidos', 'recientes'] })
    },
  })

  const cambiar = (id: string, delta: number) => {
    setAviso(null)
    enviar.reset()
    setCarrito((c) => {
      const n = Math.max(0, (c[id] ?? 0) + delta)
      const { [id]: _quitado, ...resto } = c
      void _quitado
      return n > 0 ? { ...resto, [id]: n } : resto
    })
  }

  const destino = (p: Pedido) => (p.modalidad === 'mesa' ? t('mesero.mesaN', { n: p.mesa }) : t('mesero.llevar'))
  const errorEnvio = enviar.error
  const esValidacion = errorEnvio instanceof ApiError && errorEnvio.status >= 400 && errorEnvio.status < 500

  return (
    <div className="mx-auto flex min-h-dvh max-w-[430px] flex-col">
      <header className="border-b border-linea bg-blanco px-4 pt-3 pb-3">
        <div className="flex items-center justify-between gap-2">
          <Link to="/" aria-label={t('nav.inicio')} className="rounded-full">
            <Logo />
          </Link>
          <h1 className="letrero m-0 text-[19px] leading-none">{t('mesero.titulo')}</h1>
          <Controles />
        </div>
        <div role="group" aria-label={t('mesero.modalidad')} className="mt-3 flex gap-1 rounded-[14px] bg-esmalte-2 p-1">
          {(['mesa', 'llevar'] as const).map((m) => (
            <button
              key={m}
              type="button"
              aria-pressed={modalidad === m}
              onClick={() => {
                setModalidad(m)
                enviar.reset()
              }}
              className={`min-h-11 flex-1 rounded-[11px] text-[13.5px] font-bold transition-colors ${
                modalidad === m ? 'bg-blanco text-tinta shadow-[var(--sombra-ticket)]' : 'text-tinta-2'
              }`}
            >
              {m === 'mesa' ? t('mesero.mesa') : t('mesero.llevar')}
            </button>
          ))}
        </div>
        {modalidad === 'mesa' && (
          <div role="group" aria-label={t('mesero.numeroMesa')} className="mt-2 flex items-center justify-between gap-2">
            <span className="text-[13px] font-semibold text-tinta-2">{t('mesero.numeroMesa')}</span>
            <div className="flex items-center gap-1">
              <button
                type="button"
                aria-label={t('mesero.mesaMenos')}
                disabled={mesa <= 1}
                onClick={() => setMesa((n) => Math.max(1, n - 1))}
                className={`${botonRedondo} bg-esmalte-2 text-tinta`}
              >
                <Minus size={18} aria-hidden="true" />
              </button>
              <output data-testid="mesa-numero" className="letrero min-w-12 text-center text-[19px]">
                {mesa}
              </output>
              <button
                type="button"
                aria-label={t('mesero.mesaMas')}
                onClick={() => setMesa((n) => Math.min(99, n + 1))}
                className={`${botonRedondo} bg-esmalte-2 text-tinta`}
              >
                <Plus size={18} aria-hidden="true" />
              </button>
            </div>
          </div>
        )}
      </header>

      <main className="flex flex-1 flex-col gap-4 p-3">
        {aviso && (
          <div
            role="status"
            data-testid="pedido-exito"
            className="flex items-start gap-3 rounded-[18px] bg-verde-cl p-3 text-verde-texto shadow-[inset_0_0_0_2px_var(--verde)]"
          >
            <CheckCircle2 size={24} className="mt-0.5 shrink-0" aria-hidden="true" />
            <div className="flex-1">
              <p className="m-0 text-[16px] font-bold">{t('mesero.enviado', { id: aviso.id })}</p>
              <p className="m-0 mb-2 text-[13px] font-semibold">
                {t('mesero.enviadoDetalle', { total: money(aviso.total), destino: destino(aviso) })}
              </p>
              <EstadoChip estado={aviso.estado} />
            </div>
            <button
              type="button"
              aria-label={t('mesero.nuevo')}
              onClick={() => setAviso(null)}
              className={`${botonRedondo} text-verde-texto`}
            >
              <X size={20} aria-hidden="true" />
            </button>
          </div>
        )}

        <section aria-label={t('mesero.menu')} className="grid content-start gap-2">
          {menu.isLoading && (
            <p role="status" className="m-0 p-4 text-center font-semibold text-tinta-2">
              {t('mesero.cargandoMenu')}
            </p>
          )}
          {menu.isError && (
            <div role="alert" className="grid justify-items-center gap-2 rounded-[18px] bg-locoto-cl p-4 text-center text-locoto-texto">
              <p className="m-0 font-semibold">{t('mesero.errorMenu')}</p>
              <button type="button" onClick={() => void menu.refetch()} className="pastilla bg-cobalto text-sobre-relleno">
                {t('mesero.reintentar')}
              </button>
            </div>
          )}
          {productos.map((p, i) => {
            const n = carrito[p.id] ?? 0
            return (
              <div
                key={p.id}
                data-testid={`producto-${p.id}`}
                className={`grid grid-cols-[44px_1fr_auto] items-center gap-2.5 rounded-[18px] bg-blanco px-2.5 py-2 ${
                  n > 0 ? 'shadow-[inset_0_0_0_2px_var(--cobalto)]' : ''
                }`}
              >
                <span
                  aria-hidden="true"
                  className="relative size-11 overflow-hidden rounded-full bg-blanco shadow-[inset_0_0_0_4px_var(--cobalto)] after:absolute after:inset-[9px] after:rounded-full after:bg-[var(--c)] after:content-['']"
                  style={{ '--c': COLOR_PLATITO[p.id] ?? COLORES_RESPALDO[i % COLORES_RESPALDO.length] } as React.CSSProperties}
                />
                <div className="min-w-0">
                  <b className="block text-[14px] leading-tight font-bold">{p.nombre}</b>
                  <small className="text-[12.5px] text-tinta-2">{money(p.precio)}</small>
                </div>
                <div className="flex items-center gap-1">
                  {n > 0 && (
                    <>
                      <button
                        type="button"
                        aria-label={t('mesero.quitar', { nombre: p.nombre })}
                        onClick={() => cambiar(p.id, -1)}
                        className={`${botonRedondo} bg-esmalte-2 text-tinta`}
                      >
                        <Minus size={18} aria-hidden="true" />
                      </button>
                      <output
                        aria-label={t('mesero.cantidad', { nombre: p.nombre })}
                        data-testid={`cantidad-${p.id}`}
                        className="letrero min-w-8 text-center text-[17px]"
                      >
                        {n}
                      </output>
                    </>
                  )}
                  <button
                    type="button"
                    aria-label={t('mesero.agregar', { nombre: p.nombre })}
                    onClick={() => cambiar(p.id, 1)}
                    className={`${botonRedondo} bg-cobalto text-sobre-relleno hover:bg-cobalto-osc`}
                  >
                    <Plus size={18} aria-hidden="true" />
                  </button>
                </div>
              </div>
            )
          })}
        </section>

        <section aria-labelledby="recientes-titulo" className="grid content-start gap-2">
          <h2 id="recientes-titulo" className="letrero m-0 text-[15px]">
            {t('mesero.recientes')}
          </h2>
          {recientes.isError && (
            <p role="alert" className="m-0 text-[13px] font-semibold text-locoto-texto">
              {t('mesero.errorRecientes')}
            </p>
          )}
          {recientes.data && recientes.data.length === 0 && <EmptyState mensaje={t('vacio.mesero')} />}
          {recientes.data && recientes.data.length > 0 && (
            <ul className="m-0 grid list-none gap-2 p-0" data-testid="pedidos-recientes">
              {recientes.data.map((p) => {
                const min = minutosDesde(p.creado_en, ahora)
                return (
                  <li
                    key={p.id}
                    data-testid={`reciente-${p.id}`}
                    className="flex items-center gap-3 rounded-[16px] bg-blanco px-3 py-2.5"
                  >
                    <b className="letrero text-[17px]">#{p.id}</b>
                    <div className="min-w-0 flex-1 text-[13px] leading-tight">
                      <span className="block font-bold">{destino(p)}</span>
                      <span className="text-tinta-2">
                        {money(p.total)} · {min < 1 ? t('tiempo.ahora') : t('tiempo.hace', { n: min })}
                      </span>
                    </div>
                    <EstadoChip estado={p.estado} />
                  </li>
                )
              })}
            </ul>
          )}
        </section>
      </main>

      <footer className="sticky bottom-0 border-t border-linea bg-blanco px-4 pt-3 pb-[max(0.75rem,env(safe-area-inset-bottom))]">
        {(aCocina > 0 || aBarra > 0) && (
          <div className="mb-2 flex flex-wrap gap-1.5 text-[12px] font-bold">
            {aCocina > 0 && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-esmalte-2 px-2.5 py-1.5">
                <Flame size={14} aria-hidden="true" />
                {t('mesero.aCocina', { count: aCocina })}
              </span>
            )}
            {aBarra > 0 && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-esmalte-2 px-2.5 py-1.5">
                <GlassWater size={14} aria-hidden="true" />
                {t('mesero.aBarra', { count: aBarra })}
              </span>
            )}
            {envases > 0 && (
              <span
                data-testid="envases"
                className="inline-flex items-center gap-1.5 rounded-full bg-yema-cl px-2.5 py-1.5 text-yema-texto"
              >
                <Box size={14} aria-hidden="true" />
                {t('mesero.envases', { count: envases })}
              </span>
            )}
          </div>
        )}
        {errorEnvio && (
          <p role="alert" data-testid="error-envio" className="m-0 mb-2 rounded-[12px] bg-locoto-cl px-3 py-2 text-[13px] font-semibold text-locoto-texto">
            {esValidacion ? t('mesero.errorValidacion') : t('mesero.errorEnvio')}
          </p>
        )}
        <div className="mb-3 flex items-baseline justify-between">
          <span className="text-[13px] font-semibold text-tinta-2">{t('mesero.total')}</span>
          <span data-testid="total" className="letrero text-[26px] leading-none">
            {money(total)}
          </span>
        </div>
        <button
          type="button"
          data-testid="enviar-pedido"
          disabled={lineas.length === 0 || enviar.isPending}
          aria-busy={enviar.isPending}
          onClick={() => enviar.mutate()}
          className="pastilla h-[50px] w-full bg-cobalto text-sobre-relleno hover:bg-cobalto-osc disabled:opacity-60"
        >
          {enviar.isPending ? t('mesero.enviando') : t('mesero.enviar')}
        </button>
      </footer>
    </div>
  )
}
