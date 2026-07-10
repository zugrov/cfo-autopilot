"""
Константы тарифов Starter / Pro (синхрон с frontend/src/lib/legal.ts).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

PlanName = Literal["trial", "starter", "pro", "complimentary"]


@dataclass(frozen=True)
class PlanLimits:
    accounts: int
    ai_per_month: int | None  # None = без лимита
    api: bool


PLAN_PRICES = {
    "starter": 999,
    "pro": 1999,
}

PLAN_LIMITS: dict[PlanName, PlanLimits] = {
    "starter": PlanLimits(accounts=1, ai_per_month=20, api=False),
    "pro": PlanLimits(accounts=5, ai_per_month=None, api=True),
    "trial": PlanLimits(accounts=5, ai_per_month=None, api=True),
    "complimentary": PlanLimits(accounts=5, ai_per_month=None, api=True),
}


def effective_plan(plan: str | None, status: str | None) -> PlanName:
    if plan in PLAN_LIMITS:
        return plan  # type: ignore[return-value]
    if status == "trialing":
        return "trial"
    return "starter"


def get_limits(plan: str | None, status: str | None) -> PlanLimits:
    return PLAN_LIMITS[effective_plan(plan, status)]


def check_api_access(plan: str | None, status: str | None = "active") -> bool:
    return get_limits(plan, status).api
