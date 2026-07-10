"""
Доступ к платным возможностям: подписка компании + бессрочный бесплатный доступ.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.services.billing.plans import PlanName, effective_plan, get_limits

# Бессрочный бесплатный доступ (email в нижнем регистре)
DEFAULT_COMPLIMENTARY_EMAILS = frozenset({
    "zugrome@gmail.com",
    "zugrovme@gmail.com",
})

COMPLIMENTARY_PERIOD_END = datetime(2099, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
TRIAL_DAYS = 30
ACTIVE_PLAN_DAYS = 30


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_complimentary_email(email: str) -> bool:
    return normalize_email(email) in DEFAULT_COMPLIMENTARY_EMAILS


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo:
        return dt
    return dt.replace(tzinfo=timezone.utc)


def _month_key(now: datetime | None = None) -> str:
    ts = now or _utc_now()
    return ts.strftime("%Y-%m")


async def _fetch_subscription(db: AsyncSession, company_id: uuid.UUID):
    row = await db.execute(
        text(
            "SELECT status, plan, trial_ends_at, current_period_end, "
            "ai_requests_this_month, ai_requests_month_key "
            "FROM company_subscription WHERE company_id = :cid"
        ),
        {"cid": company_id},
    )
    return row.fetchone()


async def _expire_trial_if_needed(
    db: AsyncSession,
    company_id: uuid.UUID,
    status: str,
    trial_ends_at: datetime | None,
) -> str:
    if status != "trialing" or trial_ends_at is None:
        return status

    trial_end = _as_utc(trial_ends_at)
    if trial_end and trial_end > _utc_now():
        return status

    await db.execute(
        text(
            "UPDATE company_subscription SET status = 'expired', plan = 'trial', updated_at = now() "
            "WHERE company_id = :cid"
        ),
        {"cid": company_id},
    )
    await db.commit()
    return "expired"


async def _expire_paid_period_if_needed(
    db: AsyncSession,
    company_id: uuid.UUID,
    status: str,
    current_period_end: datetime | None,
) -> str:
    if status != "active" or current_period_end is None:
        return status

    period_end = _as_utc(current_period_end)
    if period_end and period_end > _utc_now():
        return status

    await db.execute(
        text(
            "UPDATE company_subscription SET status = 'expired', updated_at = now() "
            "WHERE company_id = :cid"
        ),
        {"cid": company_id},
    )
    await db.commit()
    return "expired"


async def _ensure_subscription_current(
    db: AsyncSession,
    company_id: uuid.UUID,
    sub: tuple,
) -> str:
    status_val = await _expire_trial_if_needed(db, company_id, sub[0], sub[2])
    if status_val == "active":
        status_val = await _expire_paid_period_if_needed(
            db, company_id, status_val, sub[3]
        )
    return status_val


async def ensure_subscription_for_company(
    db: AsyncSession,
    company_id: uuid.UUID,
    owner_email: str,
) -> None:
    """Создаёт или обновляет подписку компании при регистрации/входе."""
    if is_complimentary_email(owner_email):
        await _upsert_complimentary_subscription(db, company_id)
        return

    existing = await db.execute(
        text("SELECT company_id FROM company_subscription WHERE company_id = :cid"),
        {"cid": company_id},
    )
    if existing.fetchone():
        return

    trial_ends = _utc_now() + timedelta(days=TRIAL_DAYS)
    await db.execute(
        text(
            "INSERT INTO company_subscription "
            "(company_id, status, plan, trial_ends_at, current_period_end, "
            "ai_requests_this_month, ai_requests_month_key, updated_at) "
            "VALUES (:cid, 'trialing', 'trial', :trial_ends, NULL, 0, :month_key, now())"
        ),
        {"cid": company_id, "trial_ends": trial_ends, "month_key": _month_key()},
    )


async def _upsert_complimentary_subscription(
    db: AsyncSession,
    company_id: uuid.UUID,
) -> None:
    await db.execute(
        text(
            "INSERT INTO company_subscription "
            "(company_id, status, plan, trial_ends_at, current_period_end, "
            "ai_requests_this_month, ai_requests_month_key, updated_at) "
            "VALUES (:cid, 'active', 'pro', :period_end, :period_end, 0, :month_key, now()) "
            "ON CONFLICT (company_id) DO UPDATE SET "
            "status = 'active', "
            "plan = 'pro', "
            "trial_ends_at = EXCLUDED.trial_ends_at, "
            "current_period_end = EXCLUDED.current_period_end, "
            "updated_at = now()"
        ),
        {
            "cid": company_id,
            "period_end": COMPLIMENTARY_PERIOD_END,
            "month_key": _month_key(),
        },
    )


async def get_company_plan(db: AsyncSession, company_id: uuid.UUID) -> PlanName:
    sub = await _fetch_subscription(db, company_id)
    if sub is None:
        return "trial"
    status = await _ensure_subscription_current(db, company_id, sub)
    return effective_plan(sub[1], status)


async def count_bank_accounts(db: AsyncSession, company_id: uuid.UUID) -> int:
    row = await db.execute(
        text("SELECT COUNT(*) FROM bank_account WHERE company_id = :cid"),
        {"cid": company_id},
    )
    return int(row.scalar() or 0)


async def check_account_limit(db: AsyncSession, company_id: uuid.UUID) -> None:
    """Проверка лимита расчётных счетов перед созданием нового."""
    sub = await _fetch_subscription(db, company_id)
    if sub is None:
        return

    status_val = await _ensure_subscription_current(db, company_id, sub)
    plan = effective_plan(sub[1], status_val)
    limits = get_limits(plan, status_val)
    used = await count_bank_accounts(db, company_id)

    if used >= limits.accounts:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=(
                f"Лимит тарифа: {limits.accounts} расчётный счёт. "
                "Перейдите на Pro для большего числа счетов."
            ),
        )


async def check_ai_limit(db: AsyncSession, company_id: uuid.UUID) -> None:
    """Проверка месячного лимита AI для Starter."""
    sub = await _fetch_subscription(db, company_id)
    if sub is None:
        return

    status_val, plan_raw, _, _, ai_count, month_key = sub
    status_val = await _ensure_subscription_current(db, company_id, sub)
    plan = effective_plan(plan_raw, status_val)
    limits = get_limits(plan, status_val)

    if limits.ai_per_month is None:
        return

    current_key = _month_key()
    count = ai_count
    if month_key != current_key:
        count = 0

    if count >= limits.ai_per_month:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=(
                f"Лимит AI: {limits.ai_per_month} вопросов в месяц на тарифе Starter. "
                "Перейдите на Pro для безлимитного доступа."
            ),
        )


async def increment_ai_usage(db: AsyncSession, company_id: uuid.UUID) -> None:
    sub = await _fetch_subscription(db, company_id)
    if sub is None:
        return

    current_key = _month_key()
    month_key = sub[5]
    count = sub[4] if month_key == current_key else 0

    await db.execute(
        text(
            "UPDATE company_subscription SET "
            "ai_requests_this_month = :count, "
            "ai_requests_month_key = :month_key, "
            "updated_at = now() "
            "WHERE company_id = :cid"
        ),
        {"cid": company_id, "count": count + 1, "month_key": current_key},
    )



async def has_feature_access(db: AsyncSession, user: User) -> bool:
    """
    Проверка доступа к платным действиям (импорт, AI, обязательства).
    Read-only дашборд доступен без этой проверки.
    """
    if is_complimentary_email(user.email):
        return True

    sub = await _fetch_subscription(db, user.company_id)
    if sub is None:
        return True

    status_val = await _ensure_subscription_current(db, user.company_id, sub)
    now = _utc_now()

    if status_val == "active":
        period_end = _as_utc(sub[3])
        if period_end is None:
            return True
        return period_end > now

    if status_val == "trialing":
        trial_end = _as_utc(sub[2])
        return trial_end is not None and trial_end > now

    return False


async def activate_plan_from_payment(
    db: AsyncSession,
    company_id: uuid.UUID,
    plan: str,
) -> None:
    if plan not in ("starter", "pro"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Доступны тарифы: starter, pro",
        )

    period_end = _utc_now() + timedelta(days=ACTIVE_PLAN_DAYS)
    await db.execute(
        text(
            "INSERT INTO company_subscription "
            "(company_id, status, plan, trial_ends_at, current_period_end, "
            "ai_requests_this_month, ai_requests_month_key, updated_at) "
            "VALUES (:cid, 'active', :plan, NULL, :period_end, 0, :month_key, now()) "
            "ON CONFLICT (company_id) DO UPDATE SET "
            "status = 'active', "
            "plan = EXCLUDED.plan, "
            "current_period_end = EXCLUDED.current_period_end, "
            "ai_requests_this_month = 0, "
            "ai_requests_month_key = EXCLUDED.ai_requests_month_key, "
            "updated_at = now()"
        ),
        {
            "cid": company_id,
            "plan": plan,
            "period_end": period_end,
            "month_key": _month_key(),
        },
    )


async def assert_can_create_payment(
    db: AsyncSession,
    company_id: uuid.UUID,
    plan: str,
) -> None:
    if plan not in ("starter", "pro"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Доступны тарифы: starter, pro",
        )

    sub = await _fetch_subscription(db, company_id)
    if sub is None:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Подписка не найдена",
        )

    status_val = await _ensure_subscription_current(db, company_id, sub)
    current_plan = effective_plan(sub[1], status_val)

    if status_val == "trialing":
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Оплата доступна после окончания trial",
        )

    if status_val == "expired":
        return

    if status_val == "active" and current_plan == "starter" and plan == "pro":
        return

    if status_val == "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Подписка уже активна. Оплата нужна после окончания периода.",
        )

    raise HTTPException(
        status_code=status.HTTP_402_PAYMENT_REQUIRED,
        detail="Оплата недоступна для текущего статуса подписки",
    )


async def select_plan(
    db: AsyncSession,
    company_id: uuid.UUID,
    plan: str,
) -> None:
    """Deprecated: используйте activate_plan_from_payment после webhook."""
    await activate_plan_from_payment(db, company_id, plan)


async def get_subscription_summary(db: AsyncSession, user: User) -> dict:
    """Краткий статус подписки для /auth/me и /billing/status."""
    complimentary = is_complimentary_email(user.email)

    if complimentary:
        limits = get_limits("pro", "active")
        accounts_used = await count_bank_accounts(db, user.company_id)
        return {
            "is_complimentary": True,
            "has_full_access": True,
            "status": "active",
            "plan": "pro",
            "trial_ends_at": None,
            "current_period_end": COMPLIMENTARY_PERIOD_END.isoformat(),
            "ai_requests_used": 0,
            "ai_requests_limit": None,
            "accounts_used": accounts_used,
            "accounts_limit": limits.accounts,
        }

    sub = await _fetch_subscription(db, user.company_id)
    if sub is None:
        return {
            "is_complimentary": False,
            "has_full_access": True,
            "status": None,
            "plan": None,
            "trial_ends_at": None,
            "current_period_end": None,
            "ai_requests_used": 0,
            "ai_requests_limit": None,
            "accounts_used": 0,
            "accounts_limit": None,
        }

    status_val = await _ensure_subscription_current(db, user.company_id, sub)
    plan = effective_plan(sub[1], status_val)
    limits = get_limits(plan, status_val)
    has_access = await has_feature_access(db, user)
    accounts_used = await count_bank_accounts(db, user.company_id)

    current_key = _month_key()
    ai_used = sub[4] if sub[5] == current_key else 0

    trial_ends = _as_utc(sub[2])
    period_end = _as_utc(sub[3])

    return {
        "is_complimentary": False,
        "has_full_access": has_access,
        "status": status_val,
        "plan": plan,
        "trial_ends_at": trial_ends.isoformat() if trial_ends else None,
        "current_period_end": period_end.isoformat() if period_end else None,
        "ai_requests_used": ai_used,
        "ai_requests_limit": limits.ai_per_month,
        "accounts_used": accounts_used,
        "accounts_limit": limits.accounts,
    }
