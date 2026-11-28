import { useTranslation } from 'react-i18next'
import { EmptyState } from '../components/EmptyState'

export default function Admin() {
  const { t } = useTranslation()
  return (
    <>
      <h1 className="letrero mb-4 mt-0 text-[22px] leading-none">{t('nav.admin')}</h1>
      <EmptyState mensaje={t('vacio.admin')} proximamente />
    </>
  )
}
