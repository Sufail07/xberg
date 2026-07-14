"""Celery task definitions for broker synchronisation.

Celery tasks are synchronous entrypoints; each opens its own async DB session and
drives the async :class:`BrokerSyncService` via ``asyncio.run``. The beat-driven
``poll_due_connections`` fans out one ``run_account_sync`` task per due
connection so a slow broker never blocks the others.
"""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

from xberg.core.database import async_session_factory
from xberg.core.tasks import celery_app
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


def _build_service(session: Any) -> BrokerSyncService:
    trade_service = TradeService(trades=SqlAlchemyTradeRepository(session))
    return BrokerSyncService(
        repo=SqlAlchemyBrokerSyncRepository(session),
        importer=TradeServiceSyncImporter(trade_service),
        adapter_resolver=get_adapter,
    )


async def _run_sync(connection_id: uuid.UUID) -> dict[str, Any]:
    async with async_session_factory() as session:
        service = _build_service(session)
        try:
            result = await service.run_sync(connection_id)
            await session.commit()
        except Exception:
            await session.rollback()
            raise
    return {
        "connection_id": str(result.connection_id),
        "status": result.status,
        "trades_created": result.trades_created,
        "error": result.error,
    }


async def _poll_due() -> list[str]:
    async with async_session_factory() as session:
        service = _build_service(session)
        ids = await service.list_due_connection_ids()
    return [str(i) for i in ids]


@celery_app.task(name="broker_sync.run_account_sync", bind=True, max_retries=3)
def run_account_sync(self: Any, connection_id: str) -> dict[str, Any]:  # noqa: ANN401
    """Run one synchronisation for a broker connection."""
    return asyncio.run(_run_sync(uuid.UUID(connection_id)))


@celery_app.task(name="broker_sync.poll_due_connections")
def poll_due_connections() -> int:
    """Enqueue a sync task for each connection whose poll interval has elapsed."""
    due = asyncio.run(_poll_due())
    for connection_id in due:
        run_account_sync.delay(connection_id)
    return len(due)


__all__ = ["poll_due_connections", "run_account_sync"]
