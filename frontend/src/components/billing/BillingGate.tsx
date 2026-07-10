'use client'

import { useState } from 'react'
import Link from 'next/link'
import { PLANS } from '@/lib/legal'
import { api } from '@/lib/api'

type Props = {
  onPlanSelected: () => void
}

export function BillingGate({ onPlanSelected }: Props) {
  const [isLoading, setIsLoading] = useState<'starter' | 'pro' | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handlePay = async (plan: 'starter' | 'pro') => {
    setIsLoading(plan)
    setError(null)
    try {
      const { confirmation_url } = await api.createPayment(plan)
      if (confirmation_url) {
        window.location.href = confirmation_url
        return
      }
      onPlanSelected()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Ошибка создания платежа')
      setIsLoading(null)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40" />
      <div className="relative bg-white w-full sm:max-w-lg rounded-2xl shadow-xl p-6 sm:p-8 max-h-[90vh] overflow-y-auto">
        <h2 className="text-lg font-semibold text-neutral-900">Trial закончился</h2>
        <p className="text-sm text-neutral-600 mt-2">
          Выберите тариф и оплатите подписку на 30 дней. После оплаты доступ восстановится
          автоматически.
        </p>

        {error && (
          <p className="text-xs text-red-600 bg-red-50 rounded-lg px-3 py-2 mt-4">{error}</p>
        )}

        <div className="grid sm:grid-cols-2 gap-4 mt-6">
          <div className="rounded-xl border border-neutral-200 p-5 flex flex-col">
            <p className="text-xs font-medium uppercase tracking-wide text-teal">{PLANS.starter.name}</p>
            <p className="text-2xl font-semibold text-neutral-900 mt-1 tabular-nums">
              {PLANS.starter.price.toLocaleString('ru-RU')} ₽/мес
            </p>
            <ul className="mt-4 space-y-1.5 text-xs text-neutral-600 flex-1">
              {PLANS.starter.features.map((f) => (
                <li key={f}>✓ {f}</li>
              ))}
            </ul>
            <button
              type="button"
              onClick={() => handlePay('starter')}
              disabled={isLoading !== null}
              className="mt-4 w-full py-2.5 text-sm font-medium rounded-lg border border-teal text-teal hover:bg-teal-soft disabled:opacity-50 transition-colors"
            >
              {isLoading === 'starter' ? 'Переход к оплате…' : 'Оплатить Starter'}
            </button>
          </div>

          <div className="rounded-xl border-2 border-teal p-5 flex flex-col relative">
            <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 text-[10px] font-medium px-2 py-0.5 rounded-full bg-teal text-white">
              Популярный
            </span>
            <p className="text-xs font-medium uppercase tracking-wide text-teal">{PLANS.pro.name}</p>
            <p className="text-2xl font-semibold text-neutral-900 mt-1 tabular-nums">
              {PLANS.pro.price.toLocaleString('ru-RU')} ₽/мес
            </p>
            <ul className="mt-4 space-y-1.5 text-xs text-neutral-600 flex-1">
              {PLANS.pro.features.map((f) => (
                <li key={f}>✓ {f}</li>
              ))}
            </ul>
            <button
              type="button"
              onClick={() => handlePay('pro')}
              disabled={isLoading !== null}
              className="mt-4 w-full py-2.5 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark disabled:opacity-50 transition-colors"
            >
              {isLoading === 'pro' ? 'Переход к оплате…' : 'Оплатить Pro'}
            </button>
          </div>
        </div>

        <p className="text-xs text-neutral-400 mt-4 text-center">
          Дашборд доступен в режиме просмотра.{' '}
          <Link href="/" className="text-teal hover:underline">
            На главную
          </Link>
        </p>
      </div>
    </div>
  )
}
