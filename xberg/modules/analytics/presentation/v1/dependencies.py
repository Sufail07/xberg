"""FastAPI dependency wiring for the analytics context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.cache import get_cache
from xberg.core.database import get_session
from xberg.modules.analytics.application.services import AnalyticsService
from xberg.modules.analytics.infrastructure.repositories import (
    SqlAlchemyAnalyticsReadRepository,
)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_analytics_service(session: SessionDep) -> AnalyticsService:
    """Construct the AnalyticsService wired to this request's session + cache."""
    return AnalyticsService(
        repo=SqlAlchemyAnalyticsReadRepository(session),
        cache=get_cache(),
    )


AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]


__all__ = ["AnalyticsServiceDep", "get_analytics_service"]
