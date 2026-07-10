"""JSON-схемы для загрузки данных через .json файлы."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class BankTransactionJson(BaseModel):
    txn_date: date
    amount: Decimal
    direction: Literal["credit", "debit"]
    counterparty: str | None = None
    purpose: str | None = None

    @field_validator("txn_date", mode="before")
    @classmethod
    def parse_date(cls, v: object) -> object:
        if isinstance(v, str):
            from app.services.ingestion.bank_csv_parser import _parse_date_ru
            return _parse_date_ru(v.strip())
        return v

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: object) -> object:
        if isinstance(v, str):
            from app.services.ingestion.bank_csv_parser import _normalize_amount
            return _normalize_amount(v)
        return v


class BankStatementJson(BaseModel):
    type: Literal["bank_statement"] = "bank_statement"
    transactions: list[BankTransactionJson] = Field(min_length=1)


class OnecReceivableJson(BaseModel):
    counterparty: str
    inn: str | None = None
    amount: Decimal
    aging_bucket: Literal["0_30", "31_60", "61_90", "90_plus", "unknown"] | None = None
    doc_date: date | None = None

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: object) -> object:
        if isinstance(v, str):
            from app.services.ingestion.bank_csv_parser import _normalize_amount
            return _normalize_amount(v)
        return v

    @field_validator("doc_date", mode="before")
    @classmethod
    def parse_date(cls, v: object) -> object | None:
        if v is None or v == "":
            return None
        if isinstance(v, str):
            from app.services.ingestion.bank_csv_parser import _parse_date_ru
            return _parse_date_ru(v.strip())
        return v


class OnecReceivablesJson(BaseModel):
    type: Literal["onec_receivables"] = "onec_receivables"
    as_of_date: date | None = None
    entries: list[OnecReceivableJson] = Field(min_length=1)

    @field_validator("as_of_date", mode="before")
    @classmethod
    def parse_as_of(cls, v: object) -> object | None:
        if v is None or v == "":
            return None
        if isinstance(v, str):
            from app.services.ingestion.bank_csv_parser import _parse_date_ru
            return _parse_date_ru(v.strip())
        return v
