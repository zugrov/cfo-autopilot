"""
Обработка webhook-уведомлений ЮKassa.
"""
from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.billing.access import activate_plan_from_payment
from app.services.billing.payments import get_payment_by_yookassa_id, set_payment_status
from app.services.billing.yookassa import fetch_yookassa_payment


async def process_yookassa_webhook(
    db: AsyncSession,
    payload: dict[str, Any],
) -> dict[str, str]:
    event = payload.get("event")
    obj = payload.get("object") or {}
    yk_payment_id = obj.get("id")
    if not yk_payment_id:
        return {"status": "ignored"}

    local = await get_payment_by_yookassa_id(db, yk_payment_id)
    if local is None:
        return {"status": "ignored"}

    if local["status"] == "succeeded":
        return {"status": "ok"}

    verified = await fetch_yookassa_payment(yk_payment_id)
    verified_status = verified.get("status")

    if event == "payment.succeeded" and verified_status == "succeeded":
        metadata = verified.get("metadata") or {}
        plan = metadata.get("plan") or local["plan"]
        company_id = local["company_id"]

        await activate_plan_from_payment(db, company_id, plan)
        await set_payment_status(db, local["id"], "succeeded")
        await db.commit()
        return {"status": "ok"}

    if event == "payment.canceled" or verified_status == "canceled":
        await set_payment_status(db, local["id"], "canceled")
        await db.commit()
        return {"status": "ok"}

    return {"status": "ignored"}
