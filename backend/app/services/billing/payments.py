"""
Операции с таблицей billing_payment.
"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def insert_pending_payment(
    db: AsyncSession,
    *,
    payment_id: uuid.UUID,
    company_id: uuid.UUID,
    plan: str,
    amount: int,
    idempotency_key: str,
) -> None:
    await db.execute(
        text(
            "INSERT INTO billing_payment "
            "(id, company_id, plan, amount, currency, status, idempotency_key, created_at, updated_at) "
            "VALUES (:id, :cid, :plan, :amount, 'RUB', 'pending', :idem, now(), now())"
        ),
        {
            "id": payment_id,
            "cid": company_id,
            "plan": plan,
            "amount": amount,
            "idem": idempotency_key,
        },
    )


async def update_payment_yookassa(
    db: AsyncSession,
    payment_id: uuid.UUID,
    *,
    yookassa_payment_id: str,
    confirmation_url: str,
) -> None:
    await db.execute(
        text(
            "UPDATE billing_payment SET "
            "yookassa_payment_id = :yk_id, "
            "confirmation_url = :url, "
            "updated_at = now() "
            "WHERE id = :id"
        ),
        {"id": payment_id, "yk_id": yookassa_payment_id, "url": confirmation_url},
    )


async def get_payment_by_id(
    db: AsyncSession,
    payment_id: uuid.UUID,
    company_id: uuid.UUID,
) -> dict[str, Any] | None:
    row = await db.execute(
        text(
            "SELECT id, company_id, yookassa_payment_id, plan, amount, currency, status, "
            "confirmation_url, created_at, updated_at "
            "FROM billing_payment WHERE id = :id AND company_id = :cid"
        ),
        {"id": payment_id, "cid": company_id},
    )
    rec = row.fetchone()
    if rec is None:
        return None
    return {
        "id": str(rec[0]),
        "company_id": str(rec[1]),
        "yookassa_payment_id": rec[2],
        "plan": rec[3],
        "amount": rec[4],
        "currency": rec[5],
        "status": rec[6],
        "confirmation_url": rec[7],
        "created_at": rec[8].isoformat() if rec[8] else None,
        "updated_at": rec[9].isoformat() if rec[9] else None,
    }


async def get_payment_by_yookassa_id(
    db: AsyncSession,
    yookassa_payment_id: str,
) -> dict[str, Any] | None:
    row = await db.execute(
        text(
            "SELECT id, company_id, yookassa_payment_id, plan, amount, currency, status "
            "FROM billing_payment WHERE yookassa_payment_id = :yk_id"
        ),
        {"yk_id": yookassa_payment_id},
    )
    rec = row.fetchone()
    if rec is None:
        return None
    return {
        "id": rec[0],
        "company_id": rec[1],
        "yookassa_payment_id": rec[2],
        "plan": rec[3],
        "amount": rec[4],
        "currency": rec[5],
        "status": rec[6],
    }


async def set_payment_status(
    db: AsyncSession,
    payment_id: uuid.UUID,
    status: str,
) -> None:
    await db.execute(
        text(
            "UPDATE billing_payment SET status = :status, updated_at = now() WHERE id = :id"
        ),
        {"id": payment_id, "status": status},
    )
