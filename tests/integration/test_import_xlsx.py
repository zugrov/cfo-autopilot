"""
Тест импорта xlsx — idempotency через Excel.
"""
import pytest

from .conftest import _register, auth_headers, FIXTURES_DIR

pytestmark = pytest.mark.asyncio


async def test_import_xlsx_bank(client):
    user = await _register(client, company="Xlsx Import Co")
    xlsx_path = f"{FIXTURES_DIR}/sber_sample.xlsx"

    with open(xlsx_path, "rb") as f:
        resp = await client.post(
            "/imports/bank",
            headers=auth_headers(user["token"]),
            files={"file": ("sber_sample.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
            data={"bank_key": "sber"},
        )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["imported_count"] > 0
    assert data["meta"]["original_format"] == ".xlsx"
    assert data["meta"]["normalization_method"] == "excel"
