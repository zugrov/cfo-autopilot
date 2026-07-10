'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useRouter, useSearchParams } from 'next/navigation'
import { api } from '@/lib/api'

type AuthMode = 'login' | 'register'

export function AuthForm() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const initialMode = searchParams.get('mode') === 'register' ? 'register' : 'login'

  const [mode, setMode] = useState<AuthMode>(initialMode)
  const [email, setEmail] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setError(null)
    try {
      const result =
        mode === 'register'
          ? await api.register(email, companyName)
          : await api.login(email)
      localStorage.setItem('access_token', result.access_token)
      router.push('/app')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Ошибка авторизации')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-neutral-50">
      <header className="px-4 py-4 flex items-center justify-between max-w-lg mx-auto w-full">
        <Link href="/" className="text-sm font-semibold text-neutral-900 hover:text-teal-dark transition-colors">
          ← Финансовый автопилот
        </Link>
      </header>

      <div className="flex-1 flex items-center justify-center px-4 pb-12">
        <div className="w-full max-w-md">
          <div className="bg-white rounded-2xl border border-neutral-200 shadow-sm p-6 sm:p-8">
            <div className="mb-6">
              <p className="text-xs font-medium uppercase tracking-wide text-neutral-400 mb-1">
                {mode === 'register' ? 'Начало работы' : 'С возвращением'}
              </p>
              <h1 className="text-xl font-semibold text-neutral-900">
                {mode === 'register' ? 'Создайте аккаунт' : 'Войдите в кабинет'}
              </h1>
              <p className="text-sm text-neutral-500 mt-1">
                Управление деньгами для МСБ в России
              </p>
            </div>

            <div className="flex gap-2 mb-6 p-1 bg-neutral-100 rounded-lg">
              <button
                type="button"
                onClick={() => setMode('login')}
                className={`flex-1 text-sm py-2 rounded-md font-medium transition-colors ${
                  mode === 'login'
                    ? 'bg-white text-neutral-900 shadow-sm'
                    : 'text-neutral-600 hover:text-neutral-900'
                }`}
              >
                Войти
              </button>
              <button
                type="button"
                onClick={() => setMode('register')}
                className={`flex-1 text-sm py-2 rounded-md font-medium transition-colors ${
                  mode === 'register'
                    ? 'bg-white text-neutral-900 shadow-sm'
                    : 'text-neutral-600 hover:text-neutral-900'
                }`}
              >
                Регистрация
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1.5">
                    Название компании
                  </label>
                  <input
                    type="text"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    required
                    placeholder="ООО Ромашка"
                    className="w-full px-3 py-2.5 text-sm border border-neutral-200 rounded-lg outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
                  />
                </div>
              )}
              <div>
                <label className="block text-xs font-medium text-neutral-600 mb-1.5">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  placeholder="ivan@company.ru"
                  autoComplete="email"
                  className="w-full px-3 py-2.5 text-sm border border-neutral-200 rounded-lg outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
                />
              </div>

              {error && (
                <p className="text-xs text-alert bg-alert-soft rounded-lg px-3 py-2">{error}</p>
              )}

              <button
                type="submit"
                disabled={isLoading}
                className="w-full py-2.5 text-sm font-medium bg-teal text-white rounded-lg hover:bg-teal-dark disabled:opacity-50 transition-colors"
              >
                {isLoading ? 'Загрузка…' : mode === 'register' ? 'Создать аккаунт' : 'Войти'}
              </button>
            </form>

            <p className="text-xs text-neutral-400 text-center mt-6">
              Без карты на старте · данные хранятся в РФ
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
