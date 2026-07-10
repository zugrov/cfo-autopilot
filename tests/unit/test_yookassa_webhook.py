"""Unit-тесты: webhook ЮKassa."""
import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.billing.webhook import process_yookassa_webhook
from app.services.billing.yookassa import build_receipt, plan_amount_kopecks


class TestYooKassaHelpers:
    def test_plan_amount_kopecks(self):
        assert plan_amount_kopecks("starter") == 99900
        assert plan_amount_kopecks("pro") == 199900

    def test_build_receipt_structure(self):
        with patch("app.services.billing.yookassa.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock(yookassa_vat_code=1)
            receipt = build_receipt("starter", "owner@example.com")

        assert receipt["customer"]["email"] == "owner@example.com"
        assert len(receipt["items"]) == 1
        assert receipt["items"][0]["amount"]["value"] == "999.00"
        assert receipt["items"][0]["vat_code"] == 1
        assert receipt["items"][0]["payment_subject"] == "service"


class TestWebhookIdempotency:
    @pytest.mark.asyncio
    async def test_already_succeeded_skips_activation(self):
        db = AsyncMock()
        payment_id = uuid.uuid4()
        company_id = uuid.uuid4()

        with patch(
            "app.services.billing.webhook.get_payment_by_yookassa_id",
            new=AsyncMock(
                return_value={
                    "id": payment_id,
                    "company_id": company_id,
                    "plan": "starter",
                    "status": "succeeded",
                }
            ),
        ), patch(
            "app.services.billing.webhook.activate_plan_from_payment",
            new=AsyncMock(),
        ) as mock_activate:
            result = await process_yookassa_webhook(
                db,
                {"event": "payment.succeeded", "object": {"id": "yk-123"}},
            )
            assert result == {"status": "ok"}
            mock_activate.assert_not_called()

    @pytest.mark.asyncio
    async def test_payment_succeeded_activates_plan(self):
        db = AsyncMock()
        payment_id = uuid.uuid4()
        company_id = uuid.uuid4()

        with patch(
            "app.services.billing.webhook.get_payment_by_yookassa_id",
            new=AsyncMock(
                return_value={
                    "id": payment_id,
                    "company_id": company_id,
                    "plan": "pro",
                    "status": "pending",
                }
            ),
        ), patch(
            "app.services.billing.webhook.fetch_yookassa_payment",
            new=AsyncMock(
                return_value={
                    "id": "yk-456",
                    "status": "succeeded",
                    "metadata": {"plan": "pro", "company_id": str(company_id)},
                }
            ),
        ), patch(
            "app.services.billing.webhook.activate_plan_from_payment",
            new=AsyncMock(),
        ) as mock_activate, patch(
            "app.services.billing.webhook.set_payment_status",
            new=AsyncMock(),
        ):
            result = await process_yookassa_webhook(
                db,
                {"event": "payment.succeeded", "object": {"id": "yk-456"}},
            )
            assert result == {"status": "ok"}
            mock_activate.assert_called_once_with(db, company_id, "pro")
            db.commit.assert_called_once()
