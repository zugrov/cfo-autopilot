import { SOCIAL_PROOF_HEADLINE, TESTIMONIALS } from '@/lib/landing-content'

export function SocialProof() {
  return (
    <section className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
      <p className="text-xs font-medium uppercase tracking-wide text-teal mb-2">
        {SOCIAL_PROOF_HEADLINE}
      </p>
      <h2 className="text-xl font-semibold mb-8">Что говорят собственники в пилоте</h2>
      <div className="grid sm:grid-cols-3 gap-4">
        {TESTIMONIALS.map((t) => (
          <blockquote
            key={t.quote.slice(0, 30)}
            className="bg-white rounded-xl border border-neutral-200 p-5 flex flex-col"
          >
            <p className="text-sm text-neutral-700 leading-relaxed flex-1">&ldquo;{t.quote}&rdquo;</p>
            <footer className="mt-4 pt-4 border-t border-neutral-100 text-xs text-neutral-500">
              <p className="font-medium text-neutral-700">
                {t.initials}, {t.city}
              </p>
              <p>
                {t.role} · {t.industry} · {t.turnover}
              </p>
            </footer>
          </blockquote>
        ))}
      </div>
    </section>
  )
}
