"""
LLM-извлечение табличных данных из текста документов (PDF/DOCX/MD).
"""
from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import ValidationError

from app.services.ingestion.json_csv_converter import bank_json_to_csv, onec_json_to_csv
from app.services.ingestion.schemas.upload_json import BankStatementJson, OnecReceivablesJson
from app.services.llm.adapter import extract_structured_json

SourceType = Literal["bank", "onec"]
MAX_TEXT_CHARS = 12_000

_BANK_SYSTEM = (
    "Ты извлекаешь банковские транзакции из текста документа. "
    "Верни ТОЛЬКО валидный JSON без markdown-блоков. "
    'Формат: {"type":"bank_statement","transactions":[{"txn_date":"DD.MM.YYYY",'
    '"amount":"1234.56","direction":"credit|debit","counterparty":"...","purpose":"..."}]}'
)

_ONEC_SYSTEM = (
    "Ты извлекаешь дебиторскую задолженность из ОСВ 1С. "
    "Верни ТОЛЬКО валидный JSON без markdown-блоков. "
    'Формат: {"type":"onec_receivables","as_of_date":"DD.MM.YYYY",'
    '"entries":[{"counterparty":"...","inn":"...","amount":"1234.56",'
    '"aging_bucket":"0_30|31_60|61_90|90_plus|unknown","doc_date":"DD.MM.YYYY"}]}'
)


def _strip_json_fence(text: str) -> str:
    text = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        return match.group(1).strip()
    return text


async def extract_document_rows(
    text: str,
    source_type: SourceType,
) -> tuple[bytes, dict]:
    """
    Извлекает строки через LLM и конвертирует в CSV bytes.
    """
    truncated = len(text) > MAX_TEXT_CHARS
    clipped = text[:MAX_TEXT_CHARS]

    system = _BANK_SYSTEM if source_type == "bank" else _ONEC_SYSTEM
    prompt = f"Извлеки данные из документа:\n\n{clipped}"

    raw_response = await extract_structured_json(prompt, system)
    json_text = _strip_json_fence(raw_response)

    try:
        payload = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM вернул невалидный JSON: {exc}") from exc

    meta: dict = {"normalization_method": "llm", "truncated": truncated}

    if source_type == "bank":
        try:
            model = BankStatementJson.model_validate(payload)
        except ValidationError as exc:
            raise ValueError(f"Некорректная структура bank_statement: {exc}") from exc
        csv_bytes = bank_json_to_csv(model)
        meta["rows_extracted"] = len(model.transactions)
    else:
        try:
            model = OnecReceivablesJson.model_validate(payload)
        except ValidationError as exc:
            raise ValueError(f"Некорректная структура onec_receivables: {exc}") from exc
        csv_bytes = onec_json_to_csv(model)
        meta["rows_extracted"] = len(model.entries)

    return csv_bytes, meta
