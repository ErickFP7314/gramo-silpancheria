import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../api/client'
import { ChipSintetico, Tarjeta } from '../../components/AdminPiezas'
import { useFormato } from '../../lib/useFormato'

export default function Evaluacion() {
  const { t } = useTranslation()
  const f = useFormato()
  const ev = useQuery({ queryKey: ['evaluacion'], queryFn: api.evaluacion })
  const sintetico = ev.data?.origen === 'sintetico'
  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <h1 className="letrero m-0 text-[22px] leading-none">{t('admin.pestanas.evaluacion')}</h1>
      <Tarjeta titulo={t('evaluacion.titulo')} id="t-eval">
        {ev.isError ? (
          <p role="alert" className="m-0 text-locoto-texto">{t('evaluacion.errorCarga')}</p>
        ) : ev.data === undefined ? (
          <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
        ) : (
          <>
            <div className="mb-3 flex flex-wrap items-center gap-3 text-[13px] text-tinta-2">
              {sintetico && <ChipSintetico clave="sintetico.datos" />}
              <span>{t('evaluacion.generado', { fecha: f.fecha(ev.data.generado_en) })}</span>
            </div>
            <div className="overflow-x-auto">
              <table data-testid="tabla-evaluacion" className="w-full border-collapse text-left text-[14.5px]">
                <caption className="sr-only">{t('evaluacion.titulo')}</caption>
                <thead>
                  <tr className="text-[12.5px] text-tinta-2">
                    {ev.data.columnas.map((c, i) => (
                      <th key={c.clave} scope="col" className={`py-2 pr-4 font-bold ${i > 0 ? 'text-right' : ''}`}>
                        {t(`evaluacion.col.${c.clave}`, { defaultValue: c.etiqueta })}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {ev.data.filas.map((fila, n) => (
                    <tr key={n} className="border-t border-linea">
                      {ev.data.columnas.map((c, i) => (
                        <td key={c.clave} className={`py-2.5 pr-4 ${i > 0 ? 'text-right font-bold' : ''}`}>
                          {i > 0 && /^-?\d+(\.\d+)?$/.test(fila[c.clave] ?? '') ? f.num(fila[c.clave], fila[c.clave].includes('.') ? fila[c.clave].split('.')[1].length : 0) : fila[c.clave]}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="m-0 mt-3 text-[13px] text-tinta-2">{t('evaluacion.nota')}</p>
          </>
        )}
      </Tarjeta>
    </div>
  )
}
