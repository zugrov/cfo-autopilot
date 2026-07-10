'use client'

import { useState } from 'react'
import { FAQ_ITEMS } from '@/lib/landing-content'

export function FaqSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(0)

  return (
    <section id="faq" className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
      <h2 className="text-xl font-semibold mb-2">Частые вопросы</h2>
      <p className="text-sm text-neutral-500 mb-8 max-w-xl">
        Всё, что нужно знать перед стартом.
      </p>
      <div className="space-y-2">
        {FAQ_ITEMS.map((item, i) => {
          const isOpen = openIndex === i
          return (
            <div
              key={item.question}
              className="bg-white rounded-xl border border-neutral-200 overflow-hidden"
            >
              <button
                type="button"
                onClick={() => setOpenIndex(isOpen ? null : i)}
                className="w-full flex items-center justify-between gap-4 px-5 py-4 text-left text-sm font-medium text-neutral-900 hover:bg-neutral-50 transition-colors"
                aria-expanded={isOpen}
              >
                {item.question}
                <span className="text-teal shrink-0 text-lg leading-none">{isOpen ? '−' : '+'}</span>
              </button>
              {isOpen && (
                <div className="px-5 pb-4 text-sm text-neutral-600 leading-relaxed border-t border-neutral-100 pt-3">
                  {item.answer}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </section>
  )
}
