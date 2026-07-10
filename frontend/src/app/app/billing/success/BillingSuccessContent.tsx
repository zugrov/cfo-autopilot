'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { useSearchParams } from 'next/navigation'
import { api } from '@/lib/api'

export default function BillingSuccessContent() {
  const searchParams = useSearchParams()
  const paymentId = searchParams.get('payment_id')
  const [message, setMessage] = useState('Активируем доступ…')
  const [isReady, setIsReady] = useState(false)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    if (!paymentId) {
      setMessage('Платёж не найден')
      setFailed(true)
      return
    }

    let attempts = 0
    const maxAttempts = 30
    let cancelled = false

    const poll = async () => {
      if (cancelled) return

      try {
        const billing = await api.getBillingStatus()
        if (billing.has_full_access) {
          setMessage('Доступ активирован!')
          setIsReady(true)
          return
        }

        const payment = await api.getPaymentStatus(paymentId)
        if (payment.status === 'canceled') {
          setMessage('Оплата отменена')
          setFailed(true)
          return
        }
      } catch {
        /* retry */
      }

      attempts += 1
      if (attempts >= maxAttempts) {
        setMessage('Оплата принята. Доступ активируется в течение минуты.')
        setIsReady(true)
        return
      }

      setTimeout(poll, 2000)
    }

    poll()

    return () => {
      cancelled = true
    }
  }, [paymentId])

  return (
    <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl border border-neutral-200 shadow-sm p-8 max-w-md w-full text-center">
        {!failed && !isReady && (
          <div className="w-10 h-10 border-2 border-teal border-t-transparent rounded-full animate-spin mx-auto" />
        )}
        {isReady && !failed && (
          <div className="w-10 h-10 rounded-full bg-teal-soft text-teal flex items-center justify-center mx-auto text-xl">
            ✓
          </div>
        )}
        {failed && (
          <div className="w-10 h-10 rounded-full bg-red-50 text-red-600 flex items-center justify-center mx-auto text-xl">
            ✕
          </div>
        )}

        <h1 className="text-lg font-semibold text-neutral-900 mt-4">{message}</h1>

        {isReady && !failed && (
          <Link
            href="/app"
            className="inline-block mt-6 px-6 py-2.5 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors"
          >
            Перейти в дашборд
          </Link>
        )}

        {failed && (
          <Link
            href="/app"
            className="inline-block mt-6 px-6 py-2.5 text-sm font-medium rounded-lg border border-teal text-teal hover:bg-teal-soft transition-colors"
          >
            Вернуться в приложение
          </Link>
        )}
      </div>
    </div>
  )
}
