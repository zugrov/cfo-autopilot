"""
Unit-тесты: RBAC permissions.
"""
import uuid
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import HTTPException

from app.core.rbac import (
    ROLE_PERMISSIONS,
    require_permission,
    require_role,
)
from app.models import User


def _user(role: str) -> User:
    return User(
        id=uuid.uuid4(),
        company_id=uuid.uuid4(),
        email="test@example.com",
        role=role,
        is_active=True,
    )


@pytest.fixture
def mock_db():
    return AsyncMock()


class TestRolePermissions:
    def test_viewer_read_only(self):
        perms = ROLE_PERMISSIONS["viewer"]
        assert "read" in perms
        assert "import" not in perms
        assert "create_obligation" not in perms

    def test_accountant_can_import_and_obligations(self):
        perms = ROLE_PERMISSIONS["accountant"]
        assert "import" in perms
        assert "create_obligation" in perms
        assert "manage_users" not in perms

    def test_owner_has_all_permissions(self):
        perms = ROLE_PERMISSIONS["owner"]
        assert "manage_users" in perms
        assert "admin" in perms


class TestRequirePermission:
    @pytest.mark.asyncio
    async def test_viewer_denied_import(self, mock_db):
        check = require_permission("import")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            with pytest.raises(HTTPException) as exc:
                await check(_user("viewer"), mock_db)
        assert exc.value.status_code == 403

    @pytest.mark.asyncio
    async def test_viewer_denied_create_obligation(self, mock_db):
        check = require_permission("create_obligation")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            with pytest.raises(HTTPException) as exc:
                await check(_user("viewer"), mock_db)
        assert exc.value.status_code == 403

    @pytest.mark.asyncio
    async def test_accountant_allowed_import(self, mock_db):
        check = require_permission("import")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            result = await check(_user("accountant"), mock_db)
        assert result.role == "accountant"

    @pytest.mark.asyncio
    async def test_accountant_denied_manage_users(self, mock_db):
        check = require_permission("manage_users")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            with pytest.raises(HTTPException) as exc:
                await check(_user("accountant"), mock_db)
        assert exc.value.status_code == 403


class TestRequireRole:
    @pytest.mark.asyncio
    async def test_viewer_not_owner(self, mock_db):
        check = require_role("owner")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            with pytest.raises(HTTPException) as exc:
                await check(_user("viewer"), mock_db)
        assert exc.value.status_code == 403

    @pytest.mark.asyncio
    async def test_owner_passes(self, mock_db):
        check = require_role("owner")
        with patch("app.core.rbac.has_feature_access", AsyncMock(return_value=True)):
            assert (await check(_user("owner"), mock_db)).role == "owner"
