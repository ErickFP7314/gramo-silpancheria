import { Link, useOutletContext } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { BellRing, Radio, RefreshCw, TrendingUp } from 'lucide-react'
import type { Pedido } from '../api/client'
import type { ContextoAdmin } from '../components/Shells'
import { ChipBajoMinimo, FilaMargen, RielStock, Tarjeta } from '../components/AdminPiezas'
import { EmptyState } from '../components/EmptyState'
import { EstadoChip } from '../components/EstadoChip'
import { comparar, sumar } from '../lib/decimal'
import { useAlertas, useCostos, usePedidos, useSaldos } from '../lib/useAdmin'
import { useFormato } from '../lib/useFormato'
import { leerUltimoPrecio } from '../lib/ultimoPrecio'

const mismoDia = (iso: string, ahora: Date): boolean => {
  const clave = (d: Date) => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/La_Paz' }).format(d)
  return clave(new Date(iso)) === clave(ahora)
}

export default function Admin() {
  const { t } = useTranslation()
  const f = useFormato()
  const { modoAlertas } = useOutletContext<ContextoAdmin>()
  const costos = useCostos()
  const saldos = useSaldos()
  const alertas = useAlertas()
  const pedidos = usePedidos()

  const lista: Pedido[] = pedidos.data ?? []
  const hoy = lista.filter((p) => mismoDia(p.creado_en, new Date()))
  const ventas = hoy.reduce((a, p) => sumar(a, p.total), '0.00')
  const abiertas = alertas.data ?? []
  const cambiados = (costos.data ?? []).filter((p) => p.costo_antes !== undefined && comparar(p.costo_antes, p.costo) !== 0)
  const ultimo = leerUltimoPrecio()
  const bajoMinimo = (saldos.data ?? []).filter((s) => s.bajo_minimo)
  const rieles = [...(saldos.data ?? [])].sort((a, b) => Number(b.bajo_minimo) - Number(a.bajo_minimo))

  const ModoIcono = modoAlertas === 'vivo' ? Radio : RefreshCw
  const modoClave = modoAlertas === 'vivo' ? 'estacion.vivo' : modoAlertas === 'sondeo' ? 'admin.sondeo3' : 'estacion.conectando'

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <h1 className="letrero m-0 text-[22px] leading-none">{t('admin.resumen.titulo')}</h1>

      {cambiados.length > 0 && (
        <div
          data-testid="aviso-precio"
          role="status"
          className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-[18px] bg-blanco px-4 py-3 text-[14.5px] font-semibold shadow-[inset_0_0_0_2px_var(--yema)]"
        >
          <TrendingUp size={18} aria-hidden="true" className="text-yema-texto" />
          <span>
            {ultimo
              ? t('admin.resumen.avisoPrecio', {
                  insumo: ultimo.insumo,
                  precio: f.num(ultimo.precio),
                  count: cambiados.length,
                })
              : t('admin.resumen.avisoGenerico', { count: cambiados.length })}
          </span>
          <Link to="/admin?pestana=costos" className="pastilla ml-auto bg-tinta text-esmalte">
            {t('admin.resumen.verCostos')}
          </Link>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-[20px] bg-blanco p-4 shadow-[var(--sombra-ticket)]">
          <p className="m-0 text-[13px] font-semibold text-tinta-2">{t('admin.resumen.ventasHoy')}</p>
          <p data-testid="ventas-hoy" className="letrero m-0 mt-1 text-[26px]">
            {f.bs(ventas)}
          </p>
        </div>
        <div className="rounded-[20px] bg-blanco p-4 shadow-[var(--sombra-ticket)]">
          <p className="m-0 text-[13px] font-semibold text-tinta-2">{t('admin.resumen.pedidosHoy')}</p>
          <p data-testid="pedidos-hoy" className="letrero m-0 mt-1 text-[26px]">
            {hoy.length}
          </p>
        </div>
        <div className="rounded-[20px] bg-blanco p-4 shadow-[var(--sombra-ticket)]">
          <p className="m-0 text-[13px] font-semibold text-tinta-2">{t('admin.resumen.alertasAbiertas')}</p>
          <p data-testid="alertas-total" className="letrero m-0 mt-1 text-[26px]">
            {abiertas.length}
          </p>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">
        <Tarjeta titulo={t('admin.resumen.margenes')} sub={t('admin.resumen.margenesSub')} id="t-margenes">
          {costos.isError ? (
            <p role="alert" className="m-0 text-locoto-texto">{t('admin.errorCarga')}</p>
          ) : costos.data === undefined ? (
            <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
          ) : (
            <ul data-testid="tabla-margenes" className="m-0 list-none p-0">
              {costos.data.map((p) => (
                <FilaMargen key={p.producto_id} p={p} platito={false} />
              ))}
            </ul>
          )}
        </Tarjeta>

        <div className="flex flex-col gap-4">
          <Tarjeta titulo={t('admin.resumen.alertas')} id="t-alertas">
            <p
              role="status"
              data-testid="alertas-conexion"
              data-modo={modoAlertas}
              className="m-0 mb-3 inline-flex items-center gap-1.5 text-[12.5px] font-bold text-tinta-2"
            >
              <ModoIcono size={14} aria-hidden="true" />
              {t(modoClave)}
            </p>
            {abiertas.length === 0 ? (
              <p data-testid="sin-alertas" className="m-0 text-tinta-2">{t('admin.resumen.sinAlertas')}</p>
            ) : (
              <ul className="m-0 grid list-none gap-2 p-0">
                {abiertas.map((a) => (
                  <li
                    key={a.id}
                    data-testid={`alerta-${a.insumo_id}`}
                    className="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-[14px] bg-locoto-cl px-3 py-2.5 text-locoto-texto"
                  >
                    <BellRing size={16} aria-hidden="true" />
                    <b>{a.nombre}</b>
                    <span className="font-semibold">
                      {f.cant(a.cantidad, a.unidad)} / {t('inventario.min', { valor: f.cant(a.minimo, a.unidad) })}
                    </span>
                    <span className="ml-auto text-[12.5px]">{f.hora(a.creada_en)}</span>
                  </li>
                ))}
              </ul>
            )}
          </Tarjeta>

          <Tarjeta
            titulo={t('admin.resumen.stock')}
            sub={t('admin.resumen.stockSub', { count: bajoMinimo.length })}
            id="t-stock"
          >
            <div className="grid gap-3.5">
              {rieles.map((s) => (
                <RielStock key={s.insumo_id} s={s} />
              ))}
              {saldos.data === undefined && <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>}
            </div>
            {bajoMinimo.length > 0 && (
              <p className="m-0 mt-3 flex items-center gap-2 text-[13px] text-tinta-2">
                <ChipBajoMinimo />
                {t('admin.resumen.leyendaRiel')}
              </p>
            )}
          </Tarjeta>
        </div>
      </div>

      <Tarjeta titulo={t('mesero.recientes')} id="t-pedidos">
        {lista.length === 0 ? (
          <EmptyState mensaje={t('vacio.admin')} />
        ) : (
          <ul className="m-0 grid list-none gap-2 p-0">
            {lista.slice(0, 6).map((p) => (
              <li
                key={p.id}
                data-testid={`pedido-${p.id}`}
                className="flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-linea pt-2 first:border-t-0 first:pt-0"
              >
                <b className="letrero text-[17px]">#{p.id}</b>
                <span className="text-tinta-2">
                  {p.modalidad === 'llevar' ? t('estacion.llevar') : t('mesero.mesaN', { n: p.mesa })}
                </span>
                <EstadoChip estado={p.estado} />
                <b className="ml-auto">{f.bs(p.total)}</b>
              </li>
            ))}
          </ul>
        )}
      </Tarjeta>
    </div>
  )
}
