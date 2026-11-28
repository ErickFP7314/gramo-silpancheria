import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

export default function NoEncontrada() {
  const { t } = useTranslation()
  return (
    <main className="flex flex-col items-start gap-4">
      <h1 className="letrero m-0 text-[22px]">{t('error.noEncontrada')}</h1>
      <Link to="/" className="pastilla bg-cobalto text-sobre-relleno hover:bg-cobalto-osc">
        {t('error.volver')}
      </Link>
    </main>
  )
}
