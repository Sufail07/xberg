"""FastAPI dependency wiring for the trades context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.modules.trades.application.services import TradeService
from xberg.modules.trades.infrastructure.repositories import SqlAlchemyTradeRepository

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_trade_service(session: SessionDep) -> TradeService:
    """Construct the TradeService wired to this request's session."""
    return TradeService(trades=SqlAlchemyTradeRepository(session))


TradeServiceDep = Annotated[TradeService, Depends(get_trade_service)]


__all__ = ["TradeServiceDep", "get_trade_service"]
