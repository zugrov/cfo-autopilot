import type { Metadata } from 'next'
import Link from 'next/link'
import { LegalLayout } from '@/components/landing/LegalLayout'
import { PD_OPERATOR, TRIAL_DAYS } from '@/lib/legal'

export const metadata: Metadata = {
  title: 'Пользовательское соглашение',
  robots: { index: false, follow: false },
}

export default function TermsPage() {
  return (
    <LegalLayout title="Пользовательское соглашение">
      <p>
        Настоящее Соглашение регулирует использование сервиса «Финансовый автопилот»
        (далее — Сервис). Регистрируясь, вы принимаете условия Соглашения.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">1. Предмет</h2>
      <p>
        Сервис предоставляет инструменты управленческого учёта для МСБ: прогноз движения
        денежных средств (ДДС), сигнал кассового разрыва, AI-аналитику и Telegram-дайджест.
        Сервис работает в режиме read-only и не заменяет бухгалтерский или налоговый учёт.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">2. Пробный период</h2>
      <p>
        Новым пользователям предоставляется пробный период {TRIAL_DAYS} календарных дней
        с полным доступом к функциям. Привязка банковской карты для начала trial не требуется.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">3. Обязанности пользователя</h2>
      <ul className="list-disc pl-5 space-y-1">
        <li>Предоставлять достоверный email и данные компании</li>
        <li>Загружать только те финансовые данные, на обработку которых имеет право</li>
        <li>Не передавать доступ к аккаунту третьим лицам без контроля</li>
        <li>Самостоятельно принимать управленческие решения на основе данных Сервиса</li>
      </ul>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">4. Ограничение ответственности</h2>
      <p>
        Сервис предоставляет прогнозы и аналитику «как есть». Оператор не несёт ответственности
        за управленческие и финансовые решения пользователя. Сервис не является налоговым,
        бухгалтерским или аудиторским заключением.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">5. Интеллектуальная собственность</h2>
      <p>
        Права на программное обеспечение и интерфейс Сервиса принадлежат оператору.
        Загруженные пользователем данные остаются собственностью пользователя.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">6. Персональные данные</h2>
      <p>
        Обработка персональных данных регулируется{' '}
        <Link href="/privacy" className="text-teal hover:text-teal-dark">
          Политикой обработки персональных данных
        </Link>
        .
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">7. Контакты оператора</h2>
      <p>
        {PD_OPERATOR.name}
        <br />
        Телефон: {PD_OPERATOR.phone}
        <br />
        Email:{' '}
        <a href={`mailto:${PD_OPERATOR.email}`} className="text-teal hover:text-teal-dark">
          {PD_OPERATOR.email}
        </a>
      </p>

      <p className="text-xs text-neutral-500 pt-4">
        Дата публикации: {new Date().toLocaleDateString('ru-RU')}.
      </p>
    </LegalLayout>
  )
}
