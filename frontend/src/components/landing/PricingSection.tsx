import Link from 'next/link'
import { PRICING } from '@/lib/landing-content'

type PlanCard = {
  label: string
  title: string
  price: number
  period: string
  features: readonly string[]
  cta: string
  popular?: boolean
}

function PricingCard({ plan }: { plan: PlanCard }) {
  const priceLabel =
    plan.price === 0 ? `${plan.period} · 0 ₽` : `${plan.price.toLocaleString('ru-RU')} ${plan.period}`

  return (
    <div
      className={`relative bg-white rounded-2xl p-6 sm:p-8 shadow-sm flex flex-col ${
        plan.popular
          ? 'border-2 border-teal ring-1 ring-teal/20'
          : 'border border-neutral-200'
      }`}
    >
      {plan.popular && (
        <span className="absolute -top-3 left-1/2 -translate-x-1/2 text-xs font-medium px-3 py-1 rounded-full bg-teal text-white whitespace-nowrap">
          Популярный
        </span>
      )}
      <p className="text-xs font-medium uppercase tracking-wide text-teal mb-1">{plan.label}</p>
      <h3 className="text-lg font-semibold text-neutral-900">{plan.title}</h3>
      <p className="text-2xl sm:text-3xl font-semibold text-teal mt-2 tabular-nums">{priceLabel}</p>
      <ul className="mt-6 space-y-2 text-sm text-neutral-700 flex-1">
        {plan.features.map((f) => (
          <li key={f} className="flex items-start gap-2">
            <span className="text-teal shrink-0">✓</span>
            {f}
          </li>
        ))}
      </ul>
      <Link
        href="/login?mode=register"
        className={`mt-6 inline-flex w-full justify-center px-6 py-3 text-sm font-medium rounded-lg transition-colors ${
          plan.popular
            ? 'bg-teal text-white hover:bg-teal-dark'
            : 'border border-teal text-teal hover:bg-teal-soft'
        }`}
      >
        {plan.cta}
      </Link>
    </div>
  )
}

export function PricingSection() {
  const plans: PlanCard[] = [PRICING.trial, PRICING.starter, PRICING.pro]

  return (
    <section id="pricing" className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
      <h2 className="text-xl font-semibold mb-2">Стоимость</h2>
      <p className="text-sm text-neutral-500 mb-8 max-w-xl">
        Начните без карты — полный доступ на время пробного периода.
      </p>
      <div className="grid md:grid-cols-3 gap-4 lg:gap-6 items-stretch">
        {plans.map((plan) => (
          <PricingCard key={plan.label} plan={plan} />
        ))}
      </div>
      <p className="text-xs text-neutral-500 mt-6 text-center max-w-lg mx-auto">{PRICING.note}</p>
    </section>
  )
}
