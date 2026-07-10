"""Unit-тесты FormatNormalizer."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.services.ingestion.format_normalizer import (
    detect_format,
    normalize_upload,
    _parse_markdown_table,
)
from app.services.ingestion.json_csv_converter import bank_json_to_csv, onec_json_to_csv
from app.services.ingestion.schemas.upload_json import BankStatementJson, OnecReceivablesJson

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_detect_format_supported():
    assert detect_format("report.xlsx") == ".xlsx"
    assert detect_format("data.CSV") == ".csv"


def test_detect_format_unsupported():
    with pytest.raises(ValueError, match="не поддерживается"):
        detect_format("file.zip")


def test_bank_json_to_csv():
    model = BankStatementJson.model_validate({
        "type": "bank_statement",
        "transactions": [{
            "txn_date": "02.05.2026",
            "amount": "500000",
            "direction": "credit",
            "counterparty": "ООО Тест",
            "purpose": "Оплата",
        }],
    })
    csv_bytes = bank_json_to_csv(model)
    text = csv_bytes.decode("utf-8")
    assert "Дата операции" in text
    assert "02.05.2026" in text
    assert "500000" in text


def test_onec_json_to_csv():
    model = OnecReceivablesJson.model_validate({
        "type": "onec_receivables",
        "entries": [{
            "counterparty": "ООО Альфа",
            "inn": "7701234567",
            "amount": "150000",
            "aging_bucket": "0_30",
        }],
    })
    csv_bytes = onec_json_to_csv(model)
    text = csv_bytes.decode("utf-8")
    assert "Контрагент" in text
    assert "150000" in text


def test_parse_markdown_table():
    md = """
# Отчёт
| Контрагент | 0-30 |
| --- | --- |
| ООО Альфа | 150000 |
"""
    result = _parse_markdown_table(md)
    assert result is not None
    text = result.decode("utf-8")
    assert "ООО Альфа" in text


@pytest.mark.asyncio
async def test_normalize_csv_direct():
    raw = (FIXTURES / "banks" / "sber_sample.csv").read_bytes()
    result = await normalize_upload(raw, "sber_sample.csv", "bank")
    assert result.normalization_method == "direct"
    assert "Дата операции".encode("utf-8") in result.csv_bytes


@pytest.mark.asyncio
async def test_normalize_json_bank():
    payload = {
        "type": "bank_statement",
        "transactions": [{
            "txn_date": "02.05.2026",
            "amount": "1000",
            "direction": "credit",
            "counterparty": "Тест",
        }],
    }
    raw = json.dumps(payload).encode("utf-8")
    result = await normalize_upload(raw, "data.json", "bank")
    assert result.normalization_method == "json"
    assert b"02.05.2026" in result.csv_bytes


@pytest.mark.asyncio
async def test_normalize_xlsx():
    xlsx_path = FIXTURES / "banks" / "sber_sample.xlsx"
    if not xlsx_path.exists():
        pytest.skip("fixture sber_sample.xlsx not generated")
    raw = xlsx_path.read_bytes()
    result = await normalize_upload(raw, "sber_sample.xlsx", "bank")
    assert result.normalization_method == "excel"
    assert "Дата операции".encode("utf-8") in result.csv_bytes
