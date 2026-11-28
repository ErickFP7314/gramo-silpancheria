import { useState, type FormEvent } from 'react'
import { useTranslation } from 'react-i18next'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Check, Save } from 'lucide-react'
import { ApiError, api } from '../../api/client'
import { FilaMargen, Tarjeta } from '../../components/AdminPiezas'
import { comparar } from '../../lib/decimal'
import { useCostos, useSaldos } from '../../lib/useAdmin'
import { useFormato } from '../../lib/useFormato'
import { guardarUltimoPrecio } from '../../lib/ultimoPrecio'

// Proveedor habitual de cada insumo del paquete oficial (data/oficial/03_proveedores_insumos.csv).
const PROVEEDOR_DE: Record<string, string> = {
  'INS-01': 'PROV-01', 'INS-02': 'PROV-02', 'INS-03': 'PROV-03', 'INS-04': 'PROV-04', 'INS-05': 'PROV-05',
  'INS-06': 'PROV-05', 'INS-07': 'PROV-03', 'INS-08': 'PROV-03', 'INS-09': 'PROV-03', 'INS-10': 'PROV-02',
  'INS-11': 'PROV-06', 'INS-12': 'PROV-07', 'INS-13': 'PROV-08',
}

const DECIMAL = /^\d+([.,]\d+)?$/

function FormularioPrecio() {
  const { t } = useTranslation()
  const qc = useQueryClient()
  const saldos = useSaldos()
  const [insumo, setInsumo] = useState('INS-01')
  const [proveedor, setProveedor] = useState('PROV-01')
  const [precio, setPrecio] = useState('')
  const [invalido, setInvalido] = useState(false)

  const registrar = useMutation({
    mutationFn: () => api.registrarPrecio({ proveedor_id: proveedor.trim(), insumo_id: insumo, precio: precio.replace(',', '.'), unidad_precio: 'Bs/kg' }),
    onSuccess: () => {
      const nombre = saldos.data?.find((s) => s.insumo_id === insumo)?.nombre ?? insumo
      guardarUltimoPrecio({ insumo: nombre, precio: precio.replace(',', '.') })
      setPrecio('')
      void qc.invalidateQueries({ queryKey: ['costos'] })
      void qc.invalidateQueries({ queryKey: ['recomendaciones'] })
    },
  })

  const enviar = (e: FormEvent) => {
    e.preventDefault()
    if (!DECIMAL.test(precio.trim()) || comparar(precio.trim().replace(',', '.'), '0') <= 0) {
      setInvalido(true)
      return
    }
    setInvalido(false)
    registrar.mutate()
  }

  const campo =
    'min-h-11 w-full rounded-[12px] border-[1.5px] border-linea bg-esmalte px-3 text-[15px] text-tinta'
  const error = registrar.error instanceof ApiError && registrar.error.status < 500
  return (
    <Tarjeta titulo={t('costos.registrar')} sub={t('costos.registrarSub')} id="t-precio">
      <form onSubmit={enviar} data-testid="form-precio" className="grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.4fr_1fr_1fr_auto] lg:items-end" noValidate>
        <label className="grid gap-1 text-[13px] font-semibold text-tinta-2">
          {t('costos.insumo')}
          <select
            className={campo}
            value={insumo}
            data-testid="precio-insumo"
            onChange={(e) => {
              setInsumo(e.target.value)
              setProveedor(PROVEEDOR_DE[e.target.value] ?? '')
            }}
          >
            {(saldos.data ?? [{ insumo_id: 'INS-01', nombre: 'INS-01' }]).map((s) => (
              <option key={s.insumo_id} value={s.insumo_id}>
                {s.nombre}
              </option>
            ))}
          </select>
        </label>
        <label className="grid gap-1 text-[13px] font-semibold text-tinta-2">
          {t('costos.proveedor')}
          <input className={campo} value={proveedor} data-testid="precio-proveedor" onChange={(e) => setProveedor(e.target.value)} />
        </label>
        <label className="grid gap-1 text-[13px] font-semibold text-tinta-2">
          {t('costos.precioKg')}
          <input
            className={campo}
            inputMode="decimal"
            value={precio}
            data-testid="precio-valor"
            aria-invalid={invalido}
            aria-describedby="precio-ayuda"
            placeholder="56.00"
            onChange={(e) => setPrecio(e.target.value)}
          />
        </label>
        <button type="submit" data-testid="precio-enviar" disabled={registrar.isPending} className="pastilla bg-cobalto text-sobre-relleno hover:bg-cobalto-osc disabled:opacity-60">
          <Save size={18} aria-hidden="true" />
          {registrar.isPending ? t('costos.guardando') : t('costos.guardar')}
        </button>
      </form>
      <p id="precio-ayuda" className={`m-0 mt-2 text-[13px] ${invalido ? 'font-bold text-locoto-texto' : 'text-tinta-2'}`}>
        {invalido ? t('costos.precioInvalido') : t('costos.ayudaPrecio')}
      </p>
      {registrar.isSuccess && (
        <p role="status" data-testid="precio-ok" className="m-0 mt-2 flex items-center gap-2 font-bold text-verde-texto">
          <Check size={16} aria-hidden="true" />
          {t('costos.registrado')}
        </p>
      )}
      {registrar.isError && (
        <p role="alert" className="m-0 mt-2 font-bold text-locoto-texto">
          {error ? t('costos.errorValidacion') : t('costos.errorEnvio')}
        </p>
      )}
    </Tarjeta>
  )
}

export default function Costos() {
  const { t } = useTranslation()
  const f = useFormato()
  const costos = useCostos()
  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4">
      <h1 className="letrero m-0 text-[22px] leading-none">{t('admin.pestanas.costos')}</h1>
      <FormularioPrecio />
      <Tarjeta titulo={t('admin.resumen.margenes')} sub={t('admin.resumen.margenesSub')} id="t-margenes-c">
        {costos.isError ? (
          <p role="alert" className="m-0 text-locoto-texto">{t('admin.errorCarga')}</p>
        ) : costos.data === undefined ? (
          <p className="m-0 text-tinta-2">{t('admin.cargando')}</p>
        ) : (
          <ul data-testid="tabla-margenes" className="m-0 list-none p-0">
            {costos.data.map((p) => (
              <FilaMargen key={p.producto_id} p={p} detalle />
            ))}
          </ul>
        )}
        <p className="m-0 mt-3 text-[13px] text-tinta-2">{t('costos.leyendaPlatito')}</p>
        {costos.data && (
          <p className="sr-only">{costos.data.map((p) => `${p.nombre}: ${f.pct(p.margen)}`).join('. ')}</p>
        )}
      </Tarjeta>
    </div>
  )
}
