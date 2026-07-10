'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

export function MobileStickyCta() {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > 300)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  if (!visible) return null

  return (
    <div className="md:hidden fixed bottom-0 inset-x-0 z-10 bg-white/95 backdrop-blur border-t border-neutral-200 px-4 py-3 pb-[max(0.75rem,env(safe-area-inset-bottom))]">
      <Link
        href="/login?mode=register"
        className="flex w-full justify-center px-6 py-3 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors"
      >
        Попробовать бесплатно
      </Link>
    </div>
  )
}
