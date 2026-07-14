"""FastAPI dependency wiring for the broker-sync context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.modules.broker_sync.application.services import BrokerSyncService
from xberg.modules.broker_sync.infrastructure.adapters import get_adapter
from xberg.modules.broker_sync.infrastructure.adapters.importer import (
    TradeServiceSyncImporter,
)
from xberg.modules.broker_sync.infrastructure.repositories import (
    SqlAlchemyBrokerSyncRepository,
)
from xberg.modules.trades.application.services import TradeService
from xberg.modules.trades.infrastructure.repositories import SqlAlchemyTradeRepository

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_broker_sync_service(session: SessionDep) -> BrokerSyncService:
    """Construct the BrokerSyncService with adapters + trade importer wired."""
    trade_service = TradeService(trades=SqlAlchemyTradeRepository(session))
    return BrokerSyncService(
        repo=SqlAlchemyBrokerSyncRepository(session),
        importer=TradeServiceSyncImporter(trade_service),
        adapter_resolver=get_adapter,
    )


BrokerSyncServiceDep = Annotated[BrokerSyncService, Depends(get_broker_sync_service)]


__all__ = ["BrokerSyncServiceDep", "get_broker_sync_service"]
