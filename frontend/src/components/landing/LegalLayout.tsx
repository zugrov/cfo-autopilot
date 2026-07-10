import Link from 'next/link'
import { SITE_NAME } from '@/lib/site'

type Props = {
  title: string
  children: React.ReactNode
}

export function LegalLayout({ title, children }: Props) {
  return (
    <div className="min-h-screen bg-neutral-50 text-neutral-900">
      <header className="border-b border-neutral-200 bg-white">
        <div className="max-w-3xl mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/" className="text-sm font-semibold text-teal hover:text-teal-dark">
            ← {SITE_NAME}
          </Link>
        </div>
      </header>
      <main className="max-w-3xl mx-auto px-4 py-10">
        <h1 className="text-2xl font-semibold mb-6">{title}</h1>
        <article className="prose prose-neutral prose-sm max-w-none space-y-4 text-sm text-neutral-700 leading-relaxed">
          {children}
        </article>
      </main>
    </div>
  )
}
