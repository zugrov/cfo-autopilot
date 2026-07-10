"""
Dependency: доступ к платным возможностям приложения.
"""
from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models import User
from app.services.billing.access import has_feature_access


async def require_feature_access(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> User:
    if not await has_feature_access(db, current_user):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Подписка не активна. Оформите доступ для продолжения.",
        )
    return current_user


FeatureUser = Annotated[User, Depends(require_feature_access)]
