import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../api/client'
import { RielStock, Tarjeta } from '../../components/AdminPiezas'
import { useSaldos } from '../../lib/useAdmin'
import { useFormato } from '../../lib/useFormato'

export default function Inventario() {
  const { t } = useTranslation()
  const f = useFormato()
  const saldos = useSaldos()
  const [insumo, setInsumo] = useState('INS-01')
  const kardex = useQuery({ queryKey: ['kardex', insumo], queryFn: () => api.kardex(insumo), refetchInterval: 3000 })
  const unidad = saldos.data?.find((s) => s.insumo_id === insumo)?.unidad ?? ''
  const bajo = (saldos.data ?? []).filter((s) => s.bajo_minimo).length

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <h1 className="letrero m-0 text-[22px] leading-none">{t('admin.pestanas.inventario')}</h1>
      <div className="grid gap-4 lg:grid-cols-[1fr_1.2fr]">
        <Tarjeta titulo={t('inventario.saldos')} sub={t('admin.resumen.stockSub', { count: bajo })} id="t-saldos">
          {saldos.isError ? (
            <p role="alert" className="m-0 text-locoto-texto">{t('admin.errorCarga')}</p>
          ) : saldos.data === undefined ? (
            <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
          ) : (
            <div data-testid="saldos" className="grid gap-3.5">
              {saldos.data.map((s) => (
                <RielStock key={s.insumo_id} s={s} />
              ))}
            </div>
          )}
        </Tarjeta>

        <Tarjeta titulo={t('inventario.kardex')} id="t-kardex">
          <label className="mb-3 grid max-w-sm gap-1 text-[13px] font-semibold text-tinta-2">
            {t('costos.insumo')}
            <select
              value={insumo}
              data-testid="kardex-insumo"
              onChange={(e) => setInsumo(e.target.value)}
              className="min-h-11 rounded-[12px] border-[1.5px] border-linea bg-esmalte px-3 text-[15px] text-tinta"
            >
              {(saldos.data ?? []).map((s) => (
                <option key={s.insumo_id} value={s.insumo_id}>
                  {s.nombre}
                </option>
              ))}
            </select>
          </label>
          {kardex.isError ? (
            <p role="alert" className="m-0 text-locoto-texto">{t('admin.errorCarga')}</p>
          ) : kardex.data === undefined ? (
            <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
          ) : (
            <div className="overflow-x-auto">
              <table data-testid="kardex" className="w-full border-collapse text-left text-[14px]">
                <caption className="sr-only">{t('inventario.kardex')}</caption>
                <thead>
                  <tr className="text-[12.5px] text-tinta-2">
                    <th className="py-2 pr-3 font-bold">{t('inventario.fecha')}</th>
                    <th className="py-2 pr-3 font-bold">{t('inventario.tipo')}</th>
                    <th className="py-2 pr-3 text-right font-bold">{t('inventario.cantidad')}</th>
                    <th className="py-2 pr-3 text-right font-bold">{t('inventario.saldo')}</th>
                    <th className="py-2 font-bold">{t('inventario.referencia')}</th>
                  </tr>
                </thead>
                <tbody>
                  {kardex.data.map((m) => (
                    <tr key={m.id} className="border-t border-linea">
                      <td className="py-2 pr-3 whitespace-nowrap">{f.fecha(m.creado_en)}</td>
                      <td className="py-2 pr-3">{t(`inventario.tipos.${m.tipo}`, { defaultValue: m.tipo })}</td>
                      <td className="py-2 pr-3 text-right font-bold whitespace-nowrap">{f.cant(m.cantidad, unidad)}</td>
                      <td className="py-2 pr-3 text-right whitespace-nowrap">{f.cant(m.saldo, unidad)}</td>
                      <td className="py-2 text-tinta-2">{m.referencia ?? '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Tarjeta>
      </div>
    </div>
  )
}
