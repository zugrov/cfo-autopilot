import { FAQ_ITEMS } from '@/lib/landing-content'
import { PLANS, TRIAL_DAYS } from '@/lib/legal'
import { SITE_DESCRIPTION, SITE_NAME, SITE_URL } from '@/lib/site'

export function JsonLd() {
  const software = {
    '@context': 'https://schema.org',
    '@type': 'SoftwareApplication',
    name: SITE_NAME,
    applicationCategory: 'FinanceApplication',
    operatingSystem: 'Web',
    offers: [
      {
        '@type': 'Offer',
        price: '0',
        priceCurrency: 'RUB',
        name: 'Trial',
        description: `Пробный период ${TRIAL_DAYS} дней`,
      },
      {
        '@type': 'Offer',
        price: String(PLANS.starter.price),
        priceCurrency: 'RUB',
        name: PLANS.starter.name,
        description: `До ${PLANS.starter.accounts} расчётного счёта`,
      },
      {
        '@type': 'Offer',
        price: String(PLANS.pro.price),
        priceCurrency: 'RUB',
        name: PLANS.pro.name,
        description: `До ${PLANS.pro.accounts} расчётных счетов, API, AI без лимитов`,
      },
    ],
    description: SITE_DESCRIPTION,
    inLanguage: 'ru-RU',
    areaServed: {
      '@type': 'Country',
      name: 'Россия',
    },
    audience: {
      '@type': 'BusinessAudience',
      audienceType: 'Малый и средний бизнес',
    },
  }

  const org = {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: SITE_NAME,
    url: SITE_URL,
    description: SITE_DESCRIPTION,
  }

  const faq = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: FAQ_ITEMS.map((item) => ({
      '@type': 'Question',
      name: item.question,
      acceptedAnswer: {
        '@type': 'Answer',
        text: item.answer,
      },
    })),
  }

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(software) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(org) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faq) }}
      />
    </>
  )
}
