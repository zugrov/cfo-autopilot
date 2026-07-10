"""
Router: /billing — подписка, оплата ЮKassa, webhook.
"""
from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rbac import OwnerBillingUser, ReadUser
from app.services.billing.access import assert_can_create_payment, get_subscription_summary
from app.services.billing.payments import (
    get_payment_by_id,
    insert_pending_payment,
    update_payment_yookassa,
)
from app.services.billing.webhook import process_yookassa_webhook
from app.services.billing.yookassa import (
    create_yookassa_payment,
    plan_amount_kopecks,
)
from app.services.digest.settings import ALLOWED_DIGEST_TIMES_MSK, normalize_digest_time

router = APIRouter(prefix="/billing", tags=["billing"])


class CreatePaymentRequest(BaseModel):
    plan: str


class DigestSettingsRequest(BaseModel):
    telegram_digest_time: str


async def _save_company_settings(
    db: AsyncSession,
    company_id,
    patch: dict,
) -> dict:
    row = await db.execute(
        text("SELECT settings_json FROM company WHERE id = :cid"),
        {"cid": company_id},
    )
    settings = row.scalar() or {}
    if isinstance(settings, str):
        settings = json.loads(settings)
    settings.update(patch)
    await db.execute(
        text("UPDATE company SET settings_json = CAST(:s AS jsonb) WHERE id = :cid"),
        {"s": json.dumps(settings), "cid": company_id},
    )
    return settings


@router.get("/status", summary="Статус подписки и лимитов")
async def billing_status(
    current_user: ReadUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    summary = await get_subscription_summary(db, current_user)
    settings_row = await db.execute(
        text("SELECT settings_json FROM company WHERE id = :cid"),
        {"cid": current_user.company_id},
    )
    settings_json = settings_row.scalar() or {}
    if isinstance(settings_json, str):
        settings_json = json.loads(settings_json)
    summary["telegram_digest_time"] = normalize_digest_time(
        settings_json.get("telegram_digest_time")
    )
    return summary


@router.post("/create-payment", summary="Создать платёж ЮKassa")
async def billing_create_payment(
    body: CreatePaymentRequest,
    current_user: OwnerBillingUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    await assert_can_create_payment(db, current_user.company_id, body.plan)

    settings = get_settings()
    payment_id = uuid.uuid4()
    idempotency_key = str(uuid.uuid4())
    amount = plan_amount_kopecks(body.plan)

    await insert_pending_payment(
        db,
        payment_id=payment_id,
        company_id=current_user.company_id,
        plan=body.plan,
        amount=amount,
        idempotency_key=idempotency_key,
    )

    return_url = (
        f"{settings.frontend_url.rstrip('/')}/app/billing/success"
        f"?payment_id={payment_id}"
    )

    yk_payment = await create_yookassa_payment(
        company_id=current_user.company_id,
        plan=body.plan,
        owner_email=current_user.email,
        return_url=return_url,
        idempotency_key=idempotency_key,
    )

    yk_id = yk_payment["id"]
    confirmation = yk_payment.get("confirmation") or {}
    confirmation_url = confirmation.get("confirmation_url", "")

    await update_payment_yookassa(
        db,
        payment_id,
        yookassa_payment_id=yk_id,
        confirmation_url=confirmation_url,
    )
    await db.commit()

    return {
        "payment_id": str(payment_id),
        "confirmation_url": confirmation_url,
    }


@router.get("/payments/{payment_id}", summary="Статус платежа")
async def billing_payment_status(
    payment_id: uuid.UUID,
    current_user: ReadUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    payment = await get_payment_by_id(db, payment_id, current_user.company_id)
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Платёж не найден")
    return payment


@router.post("/yookassa/webhook", summary="Webhook ЮKassa")
async def billing_yookassa_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    try:
        payload = await request.json()
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON",
        ) from exc

    return await process_yookassa_webhook(db, payload)


@router.patch("/settings", summary="Настройки компании (время дайджеста)")
async def billing_update_settings(
    body: DigestSettingsRequest,
    current_user: OwnerBillingUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    if body.telegram_digest_time not in ALLOWED_DIGEST_TIMES_MSK:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Допустимое время: 07:30, 08:00, 08:30, 09:00, 09:30",
        )
    await db.execute(
        text("SELECT set_config('app.company_id', :cid, true)"),
        {"cid": str(current_user.company_id)},
    )
    await _save_company_settings(
        db,
        current_user.company_id,
        {"telegram_digest_time": body.telegram_digest_time},
    )
    await db.commit()
    return await billing_status(current_user, db)
