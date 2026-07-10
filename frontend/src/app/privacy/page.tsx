import type { Metadata } from 'next'
import { LegalLayout } from '@/components/landing/LegalLayout'
import { PD_OPERATOR } from '@/lib/legal'

export const metadata: Metadata = {
  title: 'Политика обработки персональных данных',
  robots: { index: false, follow: false },
}

export default function PrivacyPage() {
  return (
    <LegalLayout title="Политика обработки персональных данных">
      <p>
        Настоящая Политика определяет порядок обработки и защиты персональных данных
        пользователей сервиса «Финансовый автопилот» в соответствии с Федеральным законом
        № 152-ФЗ «О персональных данных».
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">1. Оператор персональных данных</h2>
      <p>
        Оператор: {PD_OPERATOR.name}
        <br />
        Телефон: {PD_OPERATOR.phone}
        <br />
        Email:{' '}
        <a href={`mailto:${PD_OPERATOR.email}`} className="text-teal hover:text-teal-dark">
          {PD_OPERATOR.email}
        </a>
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">2. Какие данные обрабатываются</h2>
      <ul className="list-disc pl-5 space-y-1">
        <li>Адрес электронной почты и название компании при регистрации</li>
        <li>Загруженные финансовые файлы: банковские выписки, выгрузки 1С</li>
        <li>Данные, извлечённые из файлов: транзакции, обязательства, прогнозы</li>
        <li>Технические данные: IP-адрес, cookies, журнал действий в сервисе</li>
      </ul>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">3. Цели обработки</h2>
      <ul className="list-disc pl-5 space-y-1">
        <li>Предоставление функций сервиса: прогноз ДДС, сигналы риска, AI-аналитика</li>
        <li>Идентификация пользователя и обеспечение безопасности аккаунта</li>
        <li>Техническая поддержка и улучшение продукта</li>
        <li>Исполнение требований законодательства РФ</li>
      </ul>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">4. Правовые основания</h2>
      <p>
        Обработка осуществляется на основании согласия субъекта персональных данных,
        пользовательского соглашения и необходимости исполнения договора оказания услуг.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">5. Хранение и защита</h2>
      <p>
        Данные хранятся на серверах в Российской Федерации. Передача данных осуществляется
        по защищённому протоколу TLS. Доступ к сервису — read-only: оператор не проводит
        платежи и не изменяет данные в учётных системах пользователя.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">6. Передача третьим лицам</h2>
      <p>
        Персональные и финансовые данные не передаются третьим лицам, за исключением
        случаев, предусмотренных законодательством РФ, или с явного согласия пользователя.
        Для AI-анализа используются обезличенные или маскированные данные (ИНН, паспорт).
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">7. Срок хранения</h2>
      <p>
        Данные хранятся в течение срока использования сервиса и 3 лет после удаления
        аккаунта, если иной срок не установлен законом.
      </p>

      <h2 className="text-base font-semibold text-neutral-900 pt-2">8. Права субъекта</h2>
      <p>
        Вы вправе запросить доступ, уточнение, блокирование или удаление персональных данных,
        отозвать согласие на обработку, направив запрос на {PD_OPERATOR.email}.
      </p>

      <p className="text-xs text-neutral-500 pt-4">
        Дата публикации: {new Date().toLocaleDateString('ru-RU')}. Оператор вправе обновлять
        Политику; актуальная версия размещена на этой странице.
      </p>
    </LegalLayout>
  )
}
