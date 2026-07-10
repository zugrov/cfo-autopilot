"""Unit-тесты LLM document extractor."""
from __future__ import annotations

import json
from unittest.mock import AsyncMock, patch

import pytest

from app.services.ingestion.llm_document_extractor import extract_document_rows


@pytest.mark.asyncio
async def test_extract_document_rows_bank():
    llm_response = json.dumps({
        "type": "bank_statement",
        "transactions": [{
            "txn_date": "02.05.2026",
            "amount": "5000",
            "direction": "debit",
            "counterparty": "Аренда",
            "purpose": "Май",
        }],
    })

    with patch(
        "app.services.ingestion.llm_document_extractor.extract_structured_json",
        new=AsyncMock(return_value=llm_response),
    ):
        csv_bytes, meta = await extract_document_rows("Выписка за май", "bank")

    assert meta["normalization_method"] == "llm"
    text = csv_bytes.decode("utf-8")
    assert "02.05.2026" in text
    assert "5000" in text


@pytest.mark.asyncio
async def test_extract_document_rows_onec():
    llm_response = json.dumps({
        "type": "onec_receivables",
        "entries": [{
            "counterparty": "ООО Бета",
            "amount": "80000",
            "aging_bucket": "31_60",
        }],
    })

    with patch(
        "app.services.ingestion.llm_document_extractor.extract_structured_json",
        new=AsyncMock(return_value=llm_response),
    ):
        csv_bytes, meta = await extract_document_rows("ОСВ дебиторка", "onec")

    assert meta["rows_extracted"] == 1
    assert "ООО Бета".encode("utf-8") in csv_bytes
