import type { Metadata } from 'next'
import { LandingPage } from '@/components/landing/LandingPage'
import { JsonLd } from '@/components/landing/JsonLd'
import { SITE_DESCRIPTION, SITE_NAME, SITE_URL } from '@/lib/site'

export const metadata: Metadata = {
  title: `${SITE_NAME} — AI CFO для МСБ: прогноз ДДС и кассовый разрыв`,
  description: SITE_DESCRIPTION,
  keywords: [
    'прогноз ДДС',
    'кассовый разрыв',
    'AI CFO',
    'управление деньгами МСБ',
    'финансовый автопилот',
    'банковская выписка',
    '1С',
    'Telegram дайджест',
    'прогноз остатка',
    'Россия',
  ],
  metadataBase: new URL(SITE_URL),
  alternates: {
    canonical: SITE_URL,
    languages: { 'ru-RU': SITE_URL },
  },
  openGraph: {
    type: 'website',
    locale: 'ru_RU',
    url: SITE_URL,
    siteName: SITE_NAME,
    title: `${SITE_NAME} — прогноз денег для малого бизнеса`,
    description: SITE_DESCRIPTION,
  },
  twitter: {
    card: 'summary_large_image',
    title: SITE_NAME,
    description: SITE_DESCRIPTION,
  },
  robots: { index: true, follow: true },
}

export default function HomePage() {
  return (
    <>
      <JsonLd />
      <LandingPage />
    </>
  )
}
