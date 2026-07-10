export const PD_OPERATOR = {
  name: 'Зугров Максим Евгеньевич',
  phone: '+79808488480',
  email: 'zugrov@gmail.com',
}

export const TRIAL_DAYS = 30

export const PLANS = {
  starter: {
    name: 'Starter',
    price: 999,
    accounts: 1,
    features: [
      'Прогноз ДДС на 90 дней',
      'Сигнал кассового разрыва',
      'AI CFO и Telegram-дайджест',
      '1 расчётный счёт',
    ],
  },
  pro: {
    name: 'Pro',
    price: 1999,
    accounts: 5,
    features: [
      'Всё из Starter',
      'До 5 расчётных счетов',
      'API',
      'AI без лимитов',
    ],
  },
} as const
