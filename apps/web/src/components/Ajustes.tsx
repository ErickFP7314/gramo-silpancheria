import { useEffect, useId, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Settings, X } from 'lucide-react'
import { apiUrl, guardarApiUrl, probarConexion } from '../api/client'

type Prueba = 'idle' | 'probando' | 'ok' | 'error'

const clasePastilla =
  'inline-flex min-h-11 min-w-11 items-center justify-center gap-2 rounded-full border-[1.5px] border-linea bg-blanco px-3.5 text-[13.5px] font-bold text-tinta transition-colors hover:border-cobalto hover:bg-cobalto-cl hover:text-cobalto-texto'

/** Hoja de ajustes (botón del encabezado). Hoy: «Servidor», la URL base de la API (localStorage 'gramo-api'). */
export function AjustesBoton() {
  const { t } = useTranslation()
  const [abierto, setAbierto] = useState(false)
  return (
    <>
      <button
        type="button"
        data-testid="ajustes-abrir"
        className={clasePastilla}
        aria-label={t('ajustes.abrir')}
        aria-haspopup="dialog"
        onClick={() => setAbierto(true)}
      >
        <Settings size={17} strokeWidth={2} aria-hidden="true" />
      </button>
      {abierto && <HojaAjustes alCerrar={() => setAbierto(false)} />}
    </>
  )
}

function HojaAjustes({ alCerrar }: { alCerrar: () => void }) {
  const { t } = useTranslation()
  const idTitulo = useId()
  const idCampo = useId()
  const [url, setUrl] = useState(apiUrl)
  const [prueba, setPrueba] = useState<Prueba>('idle')
  const campo = useRef<HTMLInputElement>(null)

  useEffect(() => {
    campo.current?.focus()
    const alTecla = (e: KeyboardEvent) => e.key === 'Escape' && alCerrar()
    window.addEventListener('keydown', alTecla)
    return () => window.removeEventListener('keydown', alTecla)
  }, [alCerrar])

  const probar = async () => {
    setPrueba('probando')
    try {
      await probarConexion(url)
      setPrueba('ok')
    } catch {
      setPrueba('error')
    }
  }

  const guardar = () => {
    guardarApiUrl(url)
    alCerrar()
    // Los flujos SSE y las consultas en curso apuntan a la URL anterior: recarga para reabrirlos.
    window.location.reload()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-tinta/40 sm:items-center" onClick={alCerrar}>
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby={idTitulo}
        data-testid="ajustes-hoja"
        onClick={(e) => e.stopPropagation()}
        className="flex w-full max-w-md flex-col gap-4 rounded-t-2xl border border-linea bg-blanco p-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] text-tinta shadow-[var(--sombra-ticket)] sm:rounded-2xl"
      >
        <div className="flex items-center justify-between gap-3">
          <h2 id={idTitulo} className="letrero text-base">
            {t('ajustes.titulo')}
          </h2>
          <button type="button" className={clasePastilla} aria-label={t('ajustes.cerrar')} onClick={alCerrar}>
            <X size={17} strokeWidth={2} aria-hidden="true" />
          </button>
        </div>

        <div className="flex flex-col gap-1.5">
          <label htmlFor={idCampo} className="text-[13.5px] font-bold">
            {t('ajustes.servidor')}
          </label>
          <input
            ref={campo}
            id={idCampo}
            data-testid="ajustes-url"
            type="url"
            inputMode="url"
            autoCapitalize="none"
            autoCorrect="off"
            spellCheck={false}
            value={url}
            onChange={(e) => {
              setUrl(e.target.value)
              setPrueba('idle')
            }}
            className="min-h-11 rounded-lg border-[1.5px] border-linea bg-esmalte px-3 text-tinta focus:border-cobalto"
          />
          <p className="text-[12.5px] text-tinta-2">{t('ajustes.ayuda')}</p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            data-testid="ajustes-probar"
            disabled={prueba === 'probando'}
            onClick={() => void probar()}
            className="inline-flex min-h-11 items-center rounded-full border-[1.5px] border-cobalto bg-cobalto-cl px-4 text-[13.5px] font-bold text-cobalto-texto disabled:opacity-60"
          >
            {t(prueba === 'probando' ? 'ajustes.probando' : 'ajustes.probar')}
          </button>
          <span role="status" data-testid="ajustes-resultado" data-estado={prueba} className="text-[13.5px] font-bold">
            {prueba === 'ok' && <span className="rounded-full bg-verde-cl px-2.5 py-1 text-verde-texto">{t('ajustes.ok')}</span>}
            {prueba === 'error' && <span className="rounded-full bg-locoto-cl px-2.5 py-1 text-locoto-texto">{t('ajustes.error')}</span>}
          </span>
        </div>

        <div className="flex justify-end gap-2">
          <button type="button" className={clasePastilla} onClick={alCerrar}>
            {t('ajustes.cancelar')}
          </button>
          <button
            type="button"
            data-testid="ajustes-guardar"
            onClick={guardar}
            className="inline-flex min-h-11 items-center rounded-full bg-cobalto px-5 text-[13.5px] font-bold text-sobre-relleno disabled:opacity-60"
          >
            {t('ajustes.guardar')}
          </button>
        </div>
      </div>
    </div>
  )
}
