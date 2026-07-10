"""Unit-тесты: billing access и expire paid period."""
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch
import uuid

import pytest

from app.services.billing.access import (
    DEFAULT_COMPLIMENTARY_EMAILS,
    _ensure_subscription_current,
    _expire_paid_period_if_needed,
    activate_plan_from_payment,
    assert_can_create_payment,
    is_complimentary_email,
    normalize_email,
)
from fastapi import HTTPException


class TestComplimentaryAccess:
    def test_zugrome_is_complimentary(self):
        assert "zugrome@gmail.com" in DEFAULT_COMPLIMENTARY_EMAILS
        assert is_complimentary_email("zugrome@gmail.com")
        assert is_complimentary_email("  ZugRoMe@Gmail.COM  ")

    def test_zugrovme_is_complimentary(self):
        assert "zugrovme@gmail.com" in DEFAULT_COMPLIMENTARY_EMAILS
        assert is_complimentary_email("zugrovme@gmail.com")
        assert is_complimentary_email("  ZugRoVMe@Gmail.COM  ")

    def test_other_emails_not_complimentary(self):
        assert not is_complimentary_email("other@example.com")
        assert not is_complimentary_email("")

    def test_normalize_email(self):
        assert normalize_email("  Test@Mail.COM ") == "test@mail.com"


class TestExpirePaidPeriod:
    @pytest.mark.asyncio
    async def test_active_period_not_expired(self):
        db = AsyncMock()
        future = datetime.now(timezone.utc) + timedelta(days=5)
        status = await _expire_paid_period_if_needed(
            db, uuid.uuid4(), "active", future
        )
        assert status == "active"
        db.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_active_period_expired(self):
        db = AsyncMock()
        past = datetime.now(timezone.utc) - timedelta(days=1)
        company_id = uuid.uuid4()
        status = await _expire_paid_period_if_needed(
            db, company_id, "active", past
        )
        assert status == "expired"
        db.execute.assert_called_once()
        db.commit.assert_called_once()


class TestAssertCanCreatePayment:
    @pytest.mark.asyncio
    async def test_trialing_rejected(self):
        db = AsyncMock()
        company_id = uuid.uuid4()
        sub = ("trialing", "trial", datetime.now(timezone.utc) + timedelta(days=1), None, 0, "2026-07")

        with patch(
            "app.services.billing.access._fetch_subscription",
            new=AsyncMock(return_value=sub),
        ), patch(
            "app.services.billing.access._ensure_subscription_current",
            new=AsyncMock(return_value="trialing"),
        ):
            with pytest.raises(HTTPException) as exc:
                await assert_can_create_payment(db, company_id, "starter")
            assert exc.value.status_code == 402

    @pytest.mark.asyncio
    async def test_expired_allowed(self):
        db = AsyncMock()
        company_id = uuid.uuid4()
        sub = ("expired", "trial", None, None, 0, "2026-07")

        with patch(
            "app.services.billing.access._fetch_subscription",
            new=AsyncMock(return_value=sub),
        ), patch(
            "app.services.billing.access._ensure_subscription_current",
            new=AsyncMock(return_value="expired"),
        ):
            await assert_can_create_payment(db, company_id, "pro")

    @pytest.mark.asyncio
    async def test_upgrade_starter_to_pro_allowed(self):
        db = AsyncMock()
        company_id = uuid.uuid4()
        future = datetime.now(timezone.utc) + timedelta(days=10)
        sub = ("active", "starter", None, future, 0, "2026-07")

        with patch(
            "app.services.billing.access._fetch_subscription",
            new=AsyncMock(return_value=sub),
        ), patch(
            "app.services.billing.access._ensure_subscription_current",
            new=AsyncMock(return_value="active"),
        ):
            await assert_can_create_payment(db, company_id, "pro")


class TestEnsureSubscriptionCurrent:
    @pytest.mark.asyncio
    async def test_trialing_unchanged_not_recursive(self):
        db = AsyncMock()
        company_id = uuid.uuid4()
        future = datetime.now(timezone.utc) + timedelta(days=10)
        sub = ("trialing", "trial", future, None, 0, "2026-07")

        status_val = await _ensure_subscription_current(db, company_id, sub)
        assert status_val == "trialing"
        db.execute.assert_not_called()


class TestActivatePlanFromPayment:
    @pytest.mark.asyncio
    async def test_invalid_plan(self):
        db = AsyncMock()
        with pytest.raises(HTTPException) as exc:
            await activate_plan_from_payment(db, uuid.uuid4(), "enterprise")
        assert exc.value.status_code == 422

    @pytest.mark.asyncio
    async def test_valid_plan_executes_sql(self):
        db = AsyncMock()
        await activate_plan_from_payment(db, uuid.uuid4(), "starter")
        db.execute.assert_called_once()
