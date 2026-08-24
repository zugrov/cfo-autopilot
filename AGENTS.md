# Финансовый автопилот

SaaS AI CFO для МСБ в РФ: подключение к 1С и банку, ежедневный контур управления деньгами.

## Agent skills

### Issue tracker

Задачи и PRD хранятся как markdown в `.scratch/`. См. `docs/agents/issue-tracker.md`.

### Triage labels

Стандартные роли triage без переопределений. См. `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `CONTEXT.md` в корне + `docs/adr/`. См. `docs/agents/domain.md`.

## Cursor Cloud specific instructions

Монорепо: backend (FastAPI, `backend/`) + frontend (Next.js, `frontend/`) + PostgreSQL 16 + Redis 7.
Poetry установлен в `~/.local/bin` (добавлен в `~/.bashrc`). Обычные команды запуска/тестов — в `README.md`.

### Запуск сервисов при старте пода
PostgreSQL и Redis установлены системно, но НЕ стартуют автоматически. Перед работой:

```bash
sudo pg_ctlcluster 16 main start          # PostgreSQL :5432
sudo systemctl start redis-server || sudo redis-server --daemonize yes  # Redis :6379
```

Роль БД: `postgres` / пароль `password`, база `cfo_autopilot` (миграции уже применены и сохранены в снапшоте). Данные и схема переживают перезагрузку, но процессы Postgres/Redis — нет.

### Секреты / env
Infisical из `README.md` локально НЕ нужен. Dev-конфиги лежат локально (в `.gitignore`, сохранены в снапшоте): `backend/.env` и `frontend/.env.local`. Если отсутствуют — пересоздать: `DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/cfo_autopilot`, `JWT_SECRET`, `REDIS_URL=redis://localhost:6379/0` для backend; `NEXT_PUBLIC_API_URL=http://localhost:8000` для frontend. Обязателен только `DATABASE_URL`.

### Тесты
- Unit: из `backend/` → `poetry run pytest ../tests/unit/ -q` (БД не нужна).
- Integration: `conftest.py` подставляет несуществующий `DATABASE_URL` по умолчанию, поэтому его нужно передать явно: `DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/cfo_autopilot poetry run pytest ../tests/integration/ -q` (нужны запущенные Postgres+Redis).
- Известные предсуществующие падения (не связаны с окружением): 3 теста про aging-корзины дебиторки (`test_onec_osv_parser.py::...due_date_priority`, `test_dashboard.py::...account62_detail`, `...reconciliation_after_bank_and_onec`) зависят от «сегодняшней» даты и падают из-за устаревших дат в фикстурах.

### Frontend lint
`npm run lint` (`next lint`) запускается интерактивно — в репозитории нет коммита с конфигом ESLint. В CI проверка frontend — это `npm run build` (см. `.github/workflows/ci.yml`); используйте его как build-проверку.
