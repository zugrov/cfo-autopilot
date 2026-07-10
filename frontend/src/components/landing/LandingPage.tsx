import Image from 'next/image'
import Link from 'next/link'
import { MobileStickyCta } from '@/components/landing/MobileStickyCta'
import { FaqSection } from '@/components/landing/FaqSection'
import { PricingSection } from '@/components/landing/PricingSection'
import { SocialProof } from '@/components/landing/SocialProof'
import { TelegramPreview } from '@/components/landing/TelegramPreview'
import { TrustBadges } from '@/components/landing/TrustBadges'
import {
  DASHBOARD_MOCK,
  FEATURES,
  FINAL_CTA,
  HERO,
  STEPS,
} from '@/lib/landing-content'
import { PD_OPERATOR } from '@/lib/legal'
import { SITE_NAME } from '@/lib/site'

function DashboardMock() {
  return (
    <div className="bg-white rounded-2xl border border-neutral-200 shadow-lg overflow-hidden">
      <div className="p-4 sm:p-5 border-b border-neutral-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">
            Пример дашборда
          </p>
          <p className="text-sm font-semibold text-neutral-900 mt-0.5">
            {DASHBOARD_MOCK.company}
          </p>
        </div>
        <div className="flex gap-2 shrink-0">
          <Link
            href="/login?mode=register"
            className="text-xs font-medium px-3 py-1.5 rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors cursor-pointer"
          >
            Спросить
          </Link>
          <Link
            href="/login?mode=register"
            className="text-xs font-medium px-3 py-1.5 rounded-lg border border-teal text-teal hover:bg-teal-soft transition-colors cursor-pointer"
          >
            + Выписка
          </Link>
        </div>
      </div>
      <div className="p-4 sm:p-5 grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div className="rounded-xl border border-neutral-200 p-4">
          <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">
            Остаток сейчас
          </p>
          <p className="text-2xl font-semibold mt-1 tabular-nums">{DASHBOARD_MOCK.balance}</p>
        </div>
        <div className="rounded-xl border border-red-200 bg-red-50 p-4">
          <p className="text-xs font-medium uppercase tracking-wide text-red-600/70">
            Кассовый разрыв
          </p>
          <p className="text-sm font-semibold text-red-700 mt-1">{DASHBOARD_MOCK.gapDays}</p>
          <p className="text-xs text-red-600/80 mt-1">{DASHBOARD_MOCK.gapDetail}</p>
        </div>
        <div className="sm:col-span-2 rounded-xl border border-neutral-200 p-4">
          <p className="text-xs font-medium uppercase tracking-wide text-neutral-400 mb-3">
            Ближайшие обязательства
          </p>
          <ul className="space-y-2 text-sm">
            {DASHBOARD_MOCK.obligations.map((o) => (
              <li key={o.name} className="flex justify-between gap-4">
                <span className="text-neutral-700">{o.name}</span>
                <span className="text-neutral-500 shrink-0 text-right">
                  {o.amount} · {o.due}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <p className="text-xs text-neutral-500 text-center px-4 pb-4">
        Попробовать бесплатно — 30 дней без карты
      </p>
    </div>
  )
}

export function LandingPage() {
  return (
    <div className="min-h-screen bg-neutral-50 text-neutral-900 pb-24 md:pb-0">
      <header className="sticky top-0 z-20 bg-neutral-50/95 backdrop-blur border-b border-neutral-200">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <Link href="/" className="shrink-0 flex flex-col gap-1.5">
            <span className="text-2xl sm:text-3xl font-semibold text-teal leading-tight">
              {SITE_NAME}
            </span>
            <div className="flex items-center gap-2">
              <Image
                src="/maxima-consulting-mark.png"
                alt=""
                width={32}
                height={32}
                className="h-7 w-7 sm:h-8 sm:w-8"
                priority
              />
              <span className="text-sm sm:text-base font-semibold text-neutral-800 tracking-tight">
                maxima consulting
              </span>
            </div>
          </Link>
          <div className="flex items-center gap-2 sm:gap-3 shrink-0">
            <Link
              href="/login"
              className="text-sm text-neutral-600 hover:text-neutral-900 transition-colors"
            >
              Войти
            </Link>
            <Link
              href="/login?mode=register"
              className="text-sm font-medium px-3 sm:px-4 py-2 rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors whitespace-nowrap"
            >
              Начать бесплатно
            </Link>
          </div>
        </div>
      </header>

      <main>
        {/* Hero + dashboard */}
        <section className="max-w-6xl mx-auto px-4 pt-10 pb-16 sm:pt-14 sm:pb-20">
          <div className="grid lg:grid-cols-2 gap-10 lg:gap-12 items-center">
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-teal mb-3">
                {HERO.eyebrow}
              </p>
              <h1 className="text-3xl sm:text-4xl lg:text-[2.5rem] font-semibold text-neutral-900 leading-tight">
                {HERO.title}{' '}
                <span className="text-teal">{HERO.titleAccent}</span>
              </h1>
              <h2 className="sr-only">{HERO.geoHeading}</h2>
              <p className="mt-4 text-sm font-medium text-teal-dark">{HERO.reassurance}</p>
              <p className="mt-3 text-base text-neutral-600 leading-relaxed">
                {HERO.subtitle}
              </p>
              <p className="mt-2 text-sm text-neutral-500">{HERO.audience}</p>
              <div className="mt-8">
                <Link
                  href="/login?mode=register"
                  className="inline-flex justify-center px-6 py-3 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors shadow-sm"
                >
                  {HERO.ctaPrimary}
                </Link>
                <p className="mt-3 text-xs text-neutral-500">{HERO.ctaMicrocopy}</p>
                <TrustBadges />
              </div>
            </div>
            <div className="lg:pl-2">
              <DashboardMock />
            </div>
          </div>
        </section>

        <SocialProof />

        <section id="features" className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
          <h2 className="text-xl font-semibold mb-2">Что получает собственник</h2>
          <p className="text-sm text-neutral-500 mb-8 max-w-xl">
            Не заменяем бухгалтерию — даём ежедневный управленческий контур: деньги → сигнал →
            объяснение → действие.
          </p>
          <div className="grid sm:grid-cols-2 gap-4">
            {FEATURES.map((f) => (
              <div
                key={f.title}
                className="bg-white rounded-xl border border-neutral-200 p-5 hover:border-teal/30 hover:shadow-sm transition-all"
              >
                <div className="flex items-start gap-3">
                  <span className="inline-flex w-10 h-10 items-center justify-center rounded-xl bg-teal-soft text-teal text-xs font-bold shrink-0">
                    {f.icon}
                  </span>
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="text-sm font-semibold text-neutral-900">{f.title}</h3>
                      <span className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-neutral-100 text-neutral-500">
                        {f.metric}
                      </span>
                    </div>
                    <p className="text-sm text-neutral-600 mt-2 leading-relaxed">{f.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        <TelegramPreview />

        <section id="how" className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
          <h2 className="text-xl font-semibold mb-8">Три шага до первого прогноза</h2>
          <ol className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {STEPS.map((s) => (
              <li
                key={s.n}
                className="bg-white rounded-xl border border-neutral-200 p-5"
              >
                <span className="inline-flex w-8 h-8 items-center justify-center rounded-full bg-teal-soft text-teal text-sm font-semibold">
                  {s.n}
                </span>
                <h3 className="text-sm font-semibold mt-3">{s.title}</h3>
                <p className="text-sm text-neutral-600 mt-1 leading-relaxed">{s.text}</p>
              </li>
            ))}
          </ol>
        </section>

        <PricingSection />
        <FaqSection />

        <section className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
          <div className="bg-teal-soft rounded-2xl border border-teal/20 p-8 sm:p-10 text-center">
            <h2 className="text-xl sm:text-2xl font-semibold text-neutral-900">{FINAL_CTA.title}</h2>
            <p className="text-sm text-neutral-600 mt-2 max-w-md mx-auto">{FINAL_CTA.subtitle}</p>
            <Link
              href="/login?mode=register"
              className="inline-flex mt-6 px-6 py-3 text-sm font-medium rounded-lg bg-teal text-white hover:bg-teal-dark transition-colors shadow-sm"
            >
              {FINAL_CTA.cta}
            </Link>
            <p className="mt-3 text-xs text-neutral-500">{HERO.ctaMicrocopy}</p>
          </div>
        </section>
      </main>

      <footer className="border-t border-neutral-200 bg-white">
        <div className="max-w-6xl mx-auto px-4 py-10 grid grid-cols-1 sm:grid-cols-3 gap-8 text-xs text-neutral-500">
          <div>
            <p className="text-lg sm:text-xl font-semibold text-teal">{SITE_NAME}</p>
            <Image
              src="/maxima-consulting-logo.png"
              alt="maxima consulting"
              width={180}
              height={32}
              className="mt-1 h-4 w-auto"
            />
            <p className="mt-2 text-neutral-500">SaaS для управления деньгами МСБ · Россия</p>
            <p className="mt-3 text-neutral-400">
              © {new Date().getFullYear()} {SITE_NAME}
            </p>
          </div>
          <div>
            <p className="font-medium text-neutral-700 mb-2">Продукт</p>
            <ul className="space-y-1.5">
              <li>
                <a href="#features" className="hover:text-teal transition-colors">
                  Возможности
                </a>
              </li>
              <li>
                <a href="#how" className="hover:text-teal transition-colors">
                  Как это работает
                </a>
              </li>
              <li>
                <a href="#pricing" className="hover:text-teal transition-colors">
                  Стоимость
                </a>
              </li>
              <li>
                <a href="#faq" className="hover:text-teal transition-colors">
                  FAQ
                </a>
              </li>
              <li>
                <Link href="/login" className="hover:text-teal transition-colors">
                  Вход в личный кабинет
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <p className="font-medium text-neutral-700 mb-2">Правовая информация</p>
            <ul className="space-y-1.5">
              <li>
                <Link href="/privacy" className="hover:text-teal transition-colors">
                  Политика ПДн
                </Link>
              </li>
              <li>
                <Link href="/terms" className="hover:text-teal transition-colors">
                  Пользовательское соглашение
                </Link>
              </li>
            </ul>
            <p className="font-medium text-neutral-700 mt-4 mb-1">Контакты</p>
            <p>
              <a href={`mailto:${PD_OPERATOR.email}`} className="hover:text-teal transition-colors">
                {PD_OPERATOR.email}
              </a>
            </p>
            <p>
              <a href={`tel:${PD_OPERATOR.phone}`} className="hover:text-teal transition-colors">
                {PD_OPERATOR.phone}
              </a>
            </p>
          </div>
        </div>
      </footer>
      <MobileStickyCta />
    </div>
  )
}
