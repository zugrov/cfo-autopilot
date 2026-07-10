import { Suspense } from 'react'
import BillingSuccessContent from './BillingSuccessContent'

export default function BillingSuccessPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-neutral-50 flex items-center justify-center">
          <div className="w-10 h-10 border-2 border-teal border-t-transparent rounded-full animate-spin" />
        </div>
      }
    >
      <BillingSuccessContent />
    </Suspense>
  )
}
