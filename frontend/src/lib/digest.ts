/** Время ежедневного Telegram-дайджеста (МСК) */
export const DEFAULT_TELEGRAM_DIGEST_TIME_MSK = '08:00'

/** @deprecated используйте DEFAULT_TELEGRAM_DIGEST_TIME_MSK или billing status */
export const TELEGRAM_DIGEST_TIME_MSK = DEFAULT_TELEGRAM_DIGEST_TIME_MSK

export const DIGEST_TIME_OPTIONS = ['07:30', '08:00', '08:30', '09:00', '09:30'] as const

export type DigestTimeMsk = (typeof DIGEST_TIME_OPTIONS)[number]
