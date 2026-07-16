# Pilot pack — чеклист деплоя и dogfood

Руководство для запуска пилота с первым живым клиентом.

## A. Pre-flight checklist (переменные окружения)

### Обязательные

| Переменная | Где | Назначение |
|------------|-----|------------|
| `DATABASE_URL` | backend `.env` | PostgreSQL (asyncpg) |
| `JWT_SECRET` | backend `.env` | Подпись токенов (не `change-me` в prod) |
| `NEXT_PUBLIC_API_URL` | frontend `.env.local` | URL backend для браузера |

### Рекомендуемые для полного MVP

| Переменная | Назначение |
|------------|------------|
| `REDIS_URL` | ARQ worker: пересчёт снапшотов, Telegram/weekly cron |
| `OPENROUTER_API_KEY` | AI-чат (primary) |
| `YANDEX_GPT_API_KEY`, `YANDEX_GPT_FOLDER_ID` | AI fallback |
| `TELEGRAM_BOT_TOKEN` | Ежедневный Telegram-дайджест |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Email PDF-отчёт по понедельникам |

Шаблон: [`backend/.env.example`](../backend/.env.example), [`frontend/.env.local.example`](../frontend/.env.local.example).

---

## B. Deploy checklist (VPS / Yandex Cloud / Selectel)

- [ ] **Postgres 16** — в Docker Compose или managed
- [ ] **Redis 7** — доступен worker-у
- [ ] **Миграции:** `cd backend && poetry run alembic upgrade head`
- [ ] **Prod env:** `backend/.env` на сервере (не в git — см. `.gitignore`)
- [ ] **Docker prod:** `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`
- [ ] **Health:** `curl http://127.0.0.1:8010/health` → `{"status":"ok"}`
- [ ] **Smoke API:** `./scripts/pilot-smoke.sh` с `BASE_URL=https://cfo.maxima-consulting.ru/api`
- [ ] **CORS:** prod-origin в [`backend/app/main.py`](../backend/app/main.py)
- [ ] **Secrets:** JWT, LLM, Telegram, SMTP — только в env, не в git

### Docker Compose

**Локально / dev (Docker):**
```bash
docker compose up -d --build
# frontend: http://localhost:3001, backend: http://localhost:8000
```

**Prod (VPS):**
```bash
cd /var/www/cfo-autopilot

# Pre-flight: backend/.env не должен быть в git
git check-ignore -v backend/.env
git ls-files backend/.env   # пустой вывод

git fetch origin
git pull origin main

docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

Nginx: `/` → `127.0.0.1:3000`, `/api` → `127.0.0.1:8010`.

**Цикл обновления после push в GitHub:**
```bash
git pull origin main
docker compose -f docker-compose.yml -f docker-compose.prod.yml build --no-cache frontend
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --force-recreate
```

### Локальная подготовка (без Docker)

```bash
./setup-local.sh   # Postgres + Redis + мигraции
```

---

## C. Automated smoke

### Integration test (CI, без поднятого сервера)

```bash
cd backend
poetry run pytest ../tests/integration/test_pilot_smoke.py -v
```

AI-тест `test_pilot_ai_chat` пропускается без `OPENROUTER_API_KEY`.

### Live API (staging / prod)

```bash
chmod +x scripts/pilot-smoke.sh

# Локально (backend на :8000)
./scripts/pilot-smoke.sh

# Staging
BASE_URL=https://api.staging.example.com ./scripts/pilot-smoke.sh
```

Проверяет: register → import CSV → dashboard → obligations → team → audit → PDF.

---

## D. Dogfood-сценарий (~15 мин, ручной UI)

Откройте frontend (обычно `http://localhost:3001`). Отмечайте pass/fail для пилотной сессии с клиентом.

| # | Шаг | Pass |
|---|-----|------|
| 1 | **Регистрация** — email + название компании, вход без ошибок | ☐ |
| 2 | **Onboarding** — загрузка выписки (Excel/CSV/JSON и др.) без инструкции разработчика | ☐ |
| 3 | **Dashboard** — остаток, прогноз 30+ дней, сигнал дефицита (если есть данные) | ☐ |
| 4 | **Обязательства** — создать платёж, виден в списке | ☐ |
| 5 | **Операции** — drill-down в транзакции из дашборда | ☐ |
| 6 | **AI-чат** — типовой вопрос (напр. «Когда кассовый разрыв?»), ответ с цифрами | ☐ |
| 7 | **Команда** — пригласить viewer, появился в списке | ☐ |
| 8 | **Журнал** — запись «Приглашение пользователя» | ☐ |
| 9 | **PDF** — «Скачать отчёт», файл открывается | ☐ |
| 10 | *(опц.)* **Telegram** — код привязки, `/connect` в боте | ☐ |

### Критерии успеха пилота

- Клиент загружает выписку сам
- Видит свои деньги и прогноз за 3 минуты
- Доверяет цифрам (можно провалиться в операции)
- Owner управляет командой и видит журнал

---

## E. Известные ограничения MVP

- Один tenant = одна компания на регистрацию
- AI без LLM-ключей недоступен
- Email PDF без SMTP — только download
- Telegram digest без `TELEGRAM_BOT_TOKEN` — только UI
- Форматы загрузки: `.xlsx`, `.xls`, `.csv`, `.json`, `.txt`, `.md`, `.pdf`, `.docx`
- PDF/DOCX/MD без LLM-ключей — ошибка «требуется OpenRouter или YandexGPT»
- PDF-сканы без текстового слоя не поддерживаются
