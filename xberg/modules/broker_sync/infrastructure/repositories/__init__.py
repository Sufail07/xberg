"""SQLAlchemy implementation of the broker-sync repository."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.modules.broker_sync.domain.repositories import BrokerSyncRepository
from xberg.modules.broker_sync.infrastructure.models import BrokerConnection, SyncJob
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount


class SqlAlchemyBrokerSyncRepository(BrokerSyncRepository):
    """Broker connection/sync-job persistence backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_connection(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> BrokerConnection | None:
        stmt = (
            select(BrokerConnection)
            .join(TradingAccount, TradingAccount.id == BrokerConnection.account_id)
            .where(
                BrokerConnection.id == connection_id,
                TradingAccount.user_id == user_id,
                TradingAccount.deleted_at.is_(None),
            )
        )
        return await self._session.scalar(stmt)

    async def get_connection_by_account(
        self, account_id: uuid.UUID
    ) -> BrokerConnection | None:
        stmt = select(BrokerConnection).where(BrokerConnection.account_id == account_id)
        return await self._session.scalar(stmt)

    async def get_connection_for_sync(
        self, connection_id: uuid.UUID
    ) -> BrokerConnection | None:
        return await self._session.get(BrokerConnection, connection_id)

    async def list_connections(self, user_id: uuid.UUID) -> list[BrokerConnection]:
        stmt = (
            select(BrokerConnection)
            .join(TradingAccount, TradingAccount.id == BrokerConnection.account_id)
            .where(
                TradingAccount.user_id == user_id,
                TradingAccount.deleted_at.is_(None),
            )
            .order_by(BrokerConnection.created_at.asc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def list_due_connection_ids(self, limit: int = 500) -> list[uuid.UUID]:
        # Due = enabled, not manual, and (never synced OR seconds-since-last-success
        # has exceeded the poll interval). Comparison is done DB-side in seconds.
        seconds_since = func.extract(
            "epoch", func.now() - BrokerConnection.last_success_at
        )
        stmt = (
            select(BrokerConnection.id)
            .where(
                BrokerConnection.enabled.is_(True),
                BrokerConnection.platform != "manual",
                (
                    BrokerConnection.last_success_at.is_(None)
                    | (seconds_since >= BrokerConnection.poll_interval_seconds)
                ),
            )
            .limit(limit)
        )
        return list((await self._session.scalars(stmt)).all())

    async def add_connection(self, connection: BrokerConnection) -> BrokerConnection:
        self._session.add(connection)
        return connection

    async def accounts_needing_connection(
        self, user_id: uuid.UUID
    ) -> list[tuple[uuid.UUID, str]]:
        # Sync-capable accounts (not manual) with no broker_connection row yet.
        existing = select(BrokerConnection.account_id)
        stmt = select(TradingAccount.id, TradingAccount.platform).where(
            TradingAccount.user_id == user_id,
            TradingAccount.deleted_at.is_(None),
            TradingAccount.platform != "manual",
            TradingAccount.id.not_in(existing),
        )
        rows = (await self._session.execute(stmt)).all()
        return [(row[0], row[1].value) for row in rows]

    async def add_job(self, job: SyncJob) -> SyncJob:
        self._session.add(job)
        return job

    async def list_jobs(self, connection_id: uuid.UUID, limit: int = 50) -> list[SyncJob]:
        stmt = (
            select(SyncJob)
            .where(SyncJob.connection_id == connection_id)
            .order_by(SyncJob.created_at.desc())
            .limit(limit)
        )
        return list((await self._session.scalars(stmt)).all())

    async def account_credentials(self, account_id: uuid.UUID) -> dict[str, str] | None:
        account = await self._session.get(TradingAccount, account_id)
        if account is None:
            return None
        return account.credentials_enc  # decrypted transparently by EncryptedJSON

    async def account_owner(self, account_id: uuid.UUID) -> uuid.UUID | None:
        stmt = select(TradingAccount.user_id).where(TradingAccount.id == account_id)
        return await self._session.scalar(stmt)

    async def update_account_balance(
        self, account_id: uuid.UUID, balance: object
    ) -> None:
        await self._session.execute(
            update(TradingAccount)
            .where(TradingAccount.id == account_id)
            .values(current_balance=Decimal(str(balance)), last_sync_at=datetime.now(UTC))
        )

    async def owns_connection(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> bool:
        stmt = (
            select(func.count())
            .select_from(BrokerConnection)
            .join(TradingAccount, TradingAccount.id == BrokerConnection.account_id)
            .where(
                BrokerConnection.id == connection_id,
                TradingAccount.user_id == user_id,
            )
        )
        return bool(await self._session.scalar(stmt))

    async def flush(self) -> None:
        await self._session.flush()


__all__ = ["SqlAlchemyBrokerSyncRepository"]
