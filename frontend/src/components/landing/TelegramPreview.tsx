import { TELEGRAM_DIGEST_TIME_MSK } from '@/lib/digest'
import { TELEGRAM_MOCK } from '@/lib/landing-content'

export function TelegramPreview() {
  return (
    <section className="max-w-6xl mx-auto px-4 py-16 border-t border-neutral-200">
      <div className="grid lg:grid-cols-2 gap-8 items-center">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-teal mb-2">
            Ежедневная сводка
          </p>
          <h2 className="text-xl font-semibold mb-3">
            Telegram-дайджест в {TELEGRAM_DIGEST_TIME_MSK}
          </h2>
          <p className="text-sm text-neutral-600 leading-relaxed max-w-md">
            Каждое утро собственник получает сводку в Telegram: остаток, риск кассового разрыва
            и главная причина изменения баланса. Без входа в систему.
          </p>
          <p className="text-xs text-neutral-500 mt-3">
            {TELEGRAM_DIGEST_TIME_MSK} по умолчанию · можно изменить в настройках
          </p>
        </div>
        <div className="w-full max-w-sm mx-auto lg:ml-auto">
          <div className="rounded-2xl border border-neutral-200 bg-[#17212b] shadow-xl overflow-hidden">
            <div className="px-4 py-3 bg-[#242f3d] border-b border-white/5 flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-teal flex items-center justify-center text-white text-xs font-bold">
                FA
              </div>
              <div>
                <p className="text-sm font-medium text-white">{TELEGRAM_MOCK.botName}</p>
                <p className="text-xs text-white/50">bot</p>
              </div>
            </div>
            <div className="p-4 space-y-2 min-h-[220px]">
              <div className="flex justify-end">
                <div className="max-w-[85%] rounded-2xl rounded-tr-sm bg-[#2b5278] px-3 py-2">
                  <pre className="text-xs text-white whitespace-pre-wrap font-sans leading-relaxed">
                    {TELEGRAM_MOCK.lines.join('\n')}
                  </pre>
                  <p className="text-[10px] text-white/40 text-right mt-1">{TELEGRAM_MOCK.time}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
