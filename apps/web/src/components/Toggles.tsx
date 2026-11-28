import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Languages, Monitor, Moon, Sun } from 'lucide-react'
import { aplicarTema, siguienteTema, temaGuardado, type Tema } from '../lib/theme'
import { guardarIdioma, type Idioma } from '../i18n'

const ICONOS = { system: Monitor, light: Sun, dark: Moon } as const
const ETIQUETA = { system: 'tema.sistema', light: 'tema.claro', dark: 'tema.oscuro' } as const

const clasePastilla =
  'inline-flex min-h-11 min-w-11 items-center justify-center gap-2 rounded-full border-[1.5px] border-linea bg-blanco px-3.5 text-[13.5px] font-bold text-tinta transition-colors hover:border-cobalto hover:bg-cobalto-cl hover:text-cobalto-texto'

export function ThemeToggle() {
  const { t } = useTranslation()
  const [tema, setTema] = useState<Tema>(temaGuardado)
  const Icono = ICONOS[tema]
  const siguiente = siguienteTema(tema)
  return (
    <button
      type="button"
      data-testid="tema-toggle"
      data-tema={tema}
      className={clasePastilla}
      aria-label={t('tema.cambiar', { actual: t(ETIQUETA[tema]), siguiente: t(ETIQUETA[siguiente]) })}
      onClick={() => {
        aplicarTema(siguiente)
        setTema(siguiente)
      }}
    >
      <Icono size={17} strokeWidth={2} aria-hidden="true" />
      <span className="hidden sm:inline">{t(ETIQUETA[tema])}</span>
    </button>
  )
}

export function LanguageToggle() {
  const { t, i18n } = useTranslation()
  const destino: Idioma = i18n.language === 'es' ? 'en' : 'es'
  return (
    <button
      type="button"
      data-testid="idioma-toggle"
      className={clasePastilla}
      aria-label={t('idioma.cambiar')}
      lang={destino}
      onClick={() => {
        void i18n.changeLanguage(destino)
        guardarIdioma(destino)
      }}
    >
      <Languages size={17} strokeWidth={2} aria-hidden="true" />
      <span>{t('idioma.codigoDestino')}</span>
    </button>
  )
}
