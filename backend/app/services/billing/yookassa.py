"""
Клиент ЮKassa API v3 (httpx, без SDK).
"""
from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.services.billing.plans import PLAN_PRICES

YOOKASSA_API_BASE = "https://api.yookassa.ru/v3"

PLAN_LABELS = {
    "starter": "Starter",
    "pro": "Pro",
}


def _format_amount_rub(rubles: int) -> str:
    return f"{Decimal(rubles):.2f}"


def build_receipt(plan: str, customer_email: str) -> dict[str, Any]:
    """Чек 54-ФЗ для НПД: без НДС, tax_system_code не передаём."""
    settings = get_settings()
    price = PLAN_PRICES[plan]
    label = PLAN_LABELS.get(plan, plan)
    amount_str = _format_amount_rub(price)

    return {
        "customer": {"email": customer_email},
        "items": [
            {
                "description": f"Подписка CFO Autopilot, тариф {label}",
                "quantity": "1.00",
                "amount": {"value": amount_str, "currency": "RUB"},
                "vat_code": settings.yookassa_vat_code,
                "payment_mode": "full_payment",
                "payment_subject": "service",
            }
        ],
    }


def _auth() -> tuple[str, str]:
    settings = get_settings()
    if not settings.yookassa_shop_id or not settings.yookassa_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ЮKassa не настроена",
        )
    return settings.yookassa_shop_id, settings.yookassa_secret_key


async def create_yookassa_payment(
    *,
    company_id: uuid.UUID,
    plan: str,
    owner_email: str,
    return_url: str,
    idempotency_key: str,
) -> dict[str, Any]:
    """Создаёт платёж в ЮKassa и возвращает объект payment."""
    price = PLAN_PRICES[plan]
    amount_str = _format_amount_rub(price)
    payload = {
        "amount": {"value": amount_str, "currency": "RUB"},
        "confirmation": {
            "type": "redirect",
            "return_url": return_url,
        },
        "capture": True,
        "description": f"Подписка CFO Autopilot — {PLAN_LABELS.get(plan, plan)}",
        "metadata": {
            "company_id": str(company_id),
            "plan": plan,
        },
        "receipt": build_receipt(plan, owner_email),
    }

    shop_id, secret = _auth()
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{YOOKASSA_API_BASE}/payments",
            json=payload,
            auth=(shop_id, secret),
            headers={"Idempotence-Key": idempotency_key},
        )

    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"ЮKassa: {response.text[:500]}",
        )

    return response.json()


async def fetch_yookassa_payment(yookassa_payment_id: str) -> dict[str, Any]:
    """GET payment для верификации webhook."""
    shop_id, secret = _auth()
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(
            f"{YOOKASSA_API_BASE}/payments/{yookassa_payment_id}",
            auth=(shop_id, secret),
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Платёж не найден в ЮKassa",
        )
    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"ЮKassa: {response.text[:500]}",
        )

    return response.json()


def plan_amount_kopecks(plan: str) -> int:
    return PLAN_PRICES[plan] * 100
