"""Конвертация JSON-моделей в CSV bytes."""
from __future__ import annotations

import csv
import io

from app.services.ingestion.schemas.upload_json import BankStatementJson, OnecReceivablesJson


def bank_json_to_csv(model: BankStatementJson) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow([
        "Дата операции", "Приход", "Расход",
        "Наименование контрагента", "Назначение платежа",
    ])
    for txn in model.transactions:
        credit = str(txn.amount) if txn.direction == "credit" else ""
        debit = str(txn.amount) if txn.direction == "debit" else ""
        writer.writerow([
            txn.txn_date.strftime("%d.%m.%Y"),
            credit,
            debit,
            txn.counterparty or "",
            txn.purpose or "",
        ])
    return buf.getvalue().encode("utf-8")


def onec_json_to_csv(model: OnecReceivablesJson) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(["Контрагент", "ИНН", "0-30", "31-60", "61-90", "90+"])

    bucket_cols = {
        "0_30": 2, "31_60": 3, "61_90": 4, "90_plus": 5, "unknown": 2,
    }

    for entry in model.entries:
        row = ["", "", "", "", "", ""]
        row[0] = entry.counterparty
        row[1] = entry.inn or ""
        bucket = entry.aging_bucket or "unknown"
        col_idx = bucket_cols.get(bucket, 2)
        row[col_idx] = str(entry.amount)
        writer.writerow(row)

    return buf.getvalue().encode("utf-8")
