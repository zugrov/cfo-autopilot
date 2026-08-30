"""Интеграционные тесты /auth — login и complimentary auto-register."""
import uuid

import pytest

from .conftest import auth_headers


@pytest.mark.asyncio
async def test_login_unknown_user_returns_401(client):
    email = f"unknown_{uuid.uuid4().hex[:8]}@example.com"
    resp = await client.post("/auth/login", json={"email": email})
    assert resp.status_code == 401
    assert resp.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_complimentary_login_creates_account(client):
    email = "zugrome@gmail.com"
    resp = await client.post("/auth/login", json={"email": email})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data

    me = await client.get("/auth/me", headers=auth_headers(data["access_token"]))
    assert me.status_code == 200, me.text
    body = me.json()
    assert body["email"] == email
    assert body["is_complimentary"] is True
    assert body["has_full_access"] is True
