"""
FormatNormalizer — приводит загруженный файл к CSV bytes для существующих парсеров.
"""
from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass
from pathlib import PurePath
from typing import Literal

from pydantic import ValidationError

from app.services.ingestion.bank_csv_parser import _detect_encoding
from app.services.ingestion.json_csv_converter import bank_json_to_csv, onec_json_to_csv
from app.services.ingestion.schemas.upload_json import (
    BankStatementJson,
    OnecReceivablesJson,
)

SourceType = Literal["bank", "onec"]

SUPPORTED_EXTENSIONS = {
    ".xlsx", ".xls", ".csv", ".json", ".txt", ".md", ".pdf", ".docx",
}

LLM_REQUIRED_EXTENSIONS = {".pdf", ".docx", ".md"}


@dataclass
class NormalizeResult:
    csv_bytes: bytes
    original_format: str
    normalization_method: str
    meta: dict


def detect_format(filename: str) -> str:
    ext = PurePath(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Формат '{ext or 'без расширения'}' не поддерживается. Допустимо: {supported}")
    return ext


def _rows_to_csv(rows: list[list[str]]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    for row in rows:
        writer.writerow(row)
    return buf.getvalue().encode("utf-8")


def _xlsx_to_csv(raw_bytes: bytes) -> bytes:
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(raw_bytes), read_only=True, data_only=True)
    ws = wb.active
    rows: list[list[str]] = []
    for row in ws.iter_rows(values_only=True):
        rows.append(["" if cell is None else str(cell) for cell in row])
    wb.close()
    if not rows:
        raise ValueError("Excel-файл пуст")
    return _rows_to_csv(rows)


def _xls_to_csv(raw_bytes: bytes) -> bytes:
    import xlrd

    wb = xlrd.open_workbook(file_contents=raw_bytes)
    ws = wb.sheet_by_index(0)
    rows: list[list[str]] = []
    for r in range(ws.nrows):
        rows.append([str(ws.cell_value(r, c)) for c in range(ws.ncols)])
    if not rows:
        raise ValueError("Excel-файл (.xls) пуст")
    return _rows_to_csv(rows)


def _json_to_csv(raw_bytes: bytes, source_type: SourceType) -> bytes:
    try:
        payload = json.loads(raw_bytes.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"Невалидный JSON: {exc}") from exc

    if source_type == "bank":
        try:
            model = BankStatementJson.model_validate(payload)
        except ValidationError as exc:
            raise ValueError(f"Некорректная структура bank_statement: {exc}") from exc
        return bank_json_to_csv(model)

    try:
        model = OnecReceivablesJson.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(f"Некорректная структура onec_receivables: {exc}") from exc
    return onec_json_to_csv(model)


def _parse_markdown_table(text: str) -> bytes | None:
    """Извлекает первую markdown-таблицу в CSV."""
    lines = text.splitlines()
    table_lines: list[str] = []
    in_table = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            if re.match(r"^\|[\s\-:|]+\|$", stripped):
                continue
            in_table = True
            table_lines.append(stripped)
        elif in_table:
            break

    if len(table_lines) < 2:
        return None

    rows: list[list[str]] = []
    for line in table_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)

    return _rows_to_csv(rows)


def _extract_pdf_text(raw_bytes: bytes) -> str:
    import pdfplumber

    parts: list[str] = []
    try:
        with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
            for page in pdf.pages[:20]:
                text = page.extract_text()
                if text:
                    parts.append(text)
    except Exception:
        raise ValueError(
            "Не удалось прочитать PDF. Экспортируйте выписку в CSV или Excel."
        )
    result = "\n".join(parts).strip()
    if not result:
        raise ValueError("PDF не содержит извлекаемого текста (возможно, это скан)")
    return result


def _extract_docx_text(raw_bytes: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(raw_bytes))
    parts: list[str] = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            parts.append(" | ".join(cells))

    result = "\n".join(parts).strip()
    if not result:
        raise ValueError("DOCX не содержит текста или таблиц")
    return result


async def normalize_upload(
    raw_bytes: bytes,
    filename: str,
    source_type: SourceType,
) -> NormalizeResult:
    """
    Нормализует загруженный файл в CSV bytes для bank/onec парсеров.
    """
    ext = detect_format(filename)
    meta: dict = {"original_format": ext}

    if ext in (".csv", ".txt"):
        encoding = _detect_encoding(raw_bytes)
        return NormalizeResult(
            csv_bytes=raw_bytes,
            original_format=ext,
            normalization_method="direct",
            meta={**meta, "encoding": encoding},
        )

    if ext == ".xlsx":
        return NormalizeResult(
            csv_bytes=_xlsx_to_csv(raw_bytes),
            original_format=ext,
            normalization_method="excel",
            meta=meta,
        )

    if ext == ".xls":
        return NormalizeResult(
            csv_bytes=_xls_to_csv(raw_bytes),
            original_format=ext,
            normalization_method="excel",
            meta=meta,
        )

    if ext == ".json":
        return NormalizeResult(
            csv_bytes=_json_to_csv(raw_bytes, source_type),
            original_format=ext,
            normalization_method="json",
            meta=meta,
        )

    if ext == ".md":
        text = raw_bytes.decode("utf-8", errors="replace")
        md_csv = _parse_markdown_table(text)
        if md_csv:
            return NormalizeResult(
                csv_bytes=md_csv,
                original_format=ext,
                normalization_method="markdown_table",
                meta=meta,
            )
        from app.services.ingestion.llm_document_extractor import extract_document_rows

        csv_bytes, llm_meta = await extract_document_rows(text, source_type)
        return NormalizeResult(
            csv_bytes=csv_bytes,
            original_format=ext,
            normalization_method="llm",
            meta={**meta, **llm_meta},
        )

    if ext == ".pdf":
        text = _extract_pdf_text(raw_bytes)
        from app.services.ingestion.llm_document_extractor import extract_document_rows

        csv_bytes, llm_meta = await extract_document_rows(text, source_type)
        return NormalizeResult(
            csv_bytes=csv_bytes,
            original_format=ext,
            normalization_method="llm",
            meta={**meta, **llm_meta},
        )

    if ext == ".docx":
        text = _extract_docx_text(raw_bytes)
        from app.services.ingestion.llm_document_extractor import extract_document_rows

        csv_bytes, llm_meta = await extract_document_rows(text, source_type)
        return NormalizeResult(
            csv_bytes=csv_bytes,
            original_format=ext,
            normalization_method="llm",
            meta={**meta, **llm_meta},
        )

    raise ValueError(f"Формат {ext} не обработан")
