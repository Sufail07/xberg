"""FastAPI dependency wiring for the trading-accounts context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.modules.trading_accounts.application.services import TradingAccountService
from xberg.modules.trading_accounts.infrastructure.repositories import (
    SqlAlchemyPlanLimitReader,
    SqlAlchemyTradingAccountRepository,
)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_trading_account_service(session: SessionDep) -> TradingAccountService:
    """Construct the TradingAccountService wired to this request's session."""
    return TradingAccountService(
        accounts=SqlAlchemyTradingAccountRepository(session),
        plan_limits=SqlAlchemyPlanLimitReader(session),
    )


TradingAccountServiceDep = Annotated[
    TradingAccountService, Depends(get_trading_account_service)
]


__all__ = ["TradingAccountServiceDep", "get_trading_account_service"]
