import Link from 'next/link'

export default function BillingFailedPage() {
  return (
    <div className="min-h-screen bg-neutral-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl border border-neutral-200 shadow-sm p-8 max-w-md w-full text-center">
        <div className="w-10 h-10 rounded-full bg-red-50 text-red-600 flex items-center justify-center mx-auto text-xl">
          ✕
        </div>
        <h1 className="text-lg font-semibold text-neutral-900 mt-4">Оплата не прошла</h1>
        <p className="text-sm text-neutral-600 mt-2">
          Платёж был отменён или произошла ошибка. Попробуйте снова или выберите другой способ
          оплаты.
        </p>
        <Link
          href="/app"
          className="inline-block mt-6 px-6 py-2.5 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors"
        >
          Попробовать снова
        </Link>
      </div>
    </div>
  )
}
