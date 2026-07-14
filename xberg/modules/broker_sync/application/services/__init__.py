"""BrokerSyncService — runs and manages broker synchronisation.

``run_sync`` is the worker-invoked use case: load the connection + decrypted
credentials, call the platform adapter, import fetched trades via the trades
module, advance the cursor, update the account balance, and record a
:class:`SyncJob` plus rolling health. Management use cases (list, enable/disable,
job history) round out the API surface.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import UTC, datetime

from xberg.modules.broker_sync.application.dto import (
    ConnectionView,
    SyncJobView,
    SyncResult,
)
from xberg.modules.broker_sync.application.ports import SyncTradeImporter
from xberg.modules.broker_sync.domain.exceptions import (
    BrokerConnectionNotFoundError,
    BrokerUnavailableError,
    MissingCredentialsError,
)
from xberg.modules.broker_sync.domain.repositories import BrokerSyncRepository
from xberg.modules.broker_sync.domain.services import BrokerAdapter
from xberg.modules.broker_sync.infrastructure.models import (
    BrokerConnection,
    HealthState,
    SyncJob,
    SyncJobStatus,
)
from xberg.shared.domain.enums import BrokerPlatform

# Health degrades after this many consecutive failures; DOWN after more.
_DEGRADED_AFTER = 1
_DOWN_AFTER = 3

# Resolver mapping a platform to its adapter (the registry's ``get_adapter``).
AdapterFn = Callable[[BrokerPlatform], BrokerAdapter]


def _now() -> datetime:
    return datetime.now(UTC)


class BrokerSyncService:
    """Application service for broker connections and synchronisation."""

    def __init__(
        self,
        *,
        repo: BrokerSyncRepository,
        importer: SyncTradeImporter,
        adapter_resolver: AdapterFn,
    ) -> None:
        self._repo = repo
        self._importer = importer
        self._resolve_adapter = adapter_resolver

    # -- Sync (worker entrypoint) -------------------------------------------
    async def run_sync(self, connection_id: uuid.UUID) -> SyncResult:
        """Execute one synchronisation run for a connection."""
        connection = await self._repo.get_connection_for_sync(connection_id)
        if connection is None:
            raise BrokerConnectionNotFoundError()

        job = SyncJob(
            connection_id=connection.id,
            status=SyncJobStatus.RUNNING,
            started_at=_now(),
        )
        await self._repo.add_job(job)

        try:
            adapter: BrokerAdapter = self._resolve_adapter(connection.platform)
            credentials = await self._repo.account_credentials(connection.account_id)
            if credentials is None and connection.platform != BrokerPlatform.MANUAL:
                raise MissingCredentialsError()

            owner = await self._repo.account_owner(connection.account_id)
            if owner is None:
                raise BrokerConnectionNotFoundError("Connection account has no owner.")

            result = await adapter.fetch_trades(credentials or {}, dict(connection.cursor))
            outcome = await self._importer.import_broker_trades(
                owner, connection.account_id, result.trades
            )
            if result.balance is not None:
                await self._repo.update_account_balance(
                    connection.account_id, result.balance
                )

            connection.cursor = result.cursor
            self._mark_success(connection)
            job.status = SyncJobStatus.SUCCESS
            job.trades_created = outcome.created
            job.finished_at = _now()
            await self._repo.flush()
            return SyncResult(
                connection_id=connection.id,
                status="success",
                trades_created=outcome.created,
                duplicates=outcome.duplicates,
            )
        except (BrokerUnavailableError, MissingCredentialsError) as exc:
            self._mark_failure(connection, str(exc))
            job.status = SyncJobStatus.FAILED
            job.error = str(exc)
            job.finished_at = _now()
            await self._repo.flush()
            return SyncResult(
                connection_id=connection.id,
                status="failed",
                trades_created=0,
                duplicates=0,
                error=str(exc),
            )

    async def list_due_connection_ids(self, limit: int = 500) -> list[uuid.UUID]:
        return await self._repo.list_due_connection_ids(limit=limit)

    # -- Management ----------------------------------------------------------
    async def list_connections(self, user_id: uuid.UUID) -> list[ConnectionView]:
        await self._provision_missing(user_id)
        conns = await self._repo.list_connections(user_id)
        return [self._view(c) for c in conns]

    async def _provision_missing(self, user_id: uuid.UUID) -> None:
        """Create a broker connection for any sync account that lacks one.

        Keeps broker_sync decoupled from trading_accounts: rather than the account
        module reaching in, this context lazily materialises its own connection
        rows for the user's sync-capable accounts.
        """
        missing = await self._repo.accounts_needing_connection(user_id)
        if not missing:
            return
        for account_id, platform in missing:
            await self._repo.add_connection(
                BrokerConnection(
                    account_id=account_id,
                    platform=BrokerPlatform(platform),
                )
            )
        await self._repo.flush()

    async def get_connection(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> ConnectionView:
        conn = await self._repo.get_connection(user_id, connection_id)
        if conn is None:
            raise BrokerConnectionNotFoundError()
        return self._view(conn)

    async def set_enabled(
        self, user_id: uuid.UUID, connection_id: uuid.UUID, enabled: bool
    ) -> ConnectionView:
        conn = await self._repo.get_connection(user_id, connection_id)
        if conn is None:
            raise BrokerConnectionNotFoundError()
        conn.enabled = enabled
        await self._repo.flush()
        return self._view(conn)

    async def trigger_sync(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> uuid.UUID:
        """Validate ownership and return the connection id for enqueueing."""
        if not await self._repo.owns_connection(user_id, connection_id):
            raise BrokerConnectionNotFoundError()
        return connection_id

    async def list_jobs(
        self, user_id: uuid.UUID, connection_id: uuid.UUID, limit: int = 50
    ) -> list[SyncJobView]:
        if not await self._repo.owns_connection(user_id, connection_id):
            raise BrokerConnectionNotFoundError()
        jobs = await self._repo.list_jobs(connection_id, limit=limit)
        return [
            SyncJobView(
                id=j.id,
                connection_id=j.connection_id,
                status=j.status.value,
                started_at=j.started_at,
                finished_at=j.finished_at,
                trades_created=j.trades_created,
                trades_updated=j.trades_updated,
                error=j.error,
                created_at=j.created_at,
            )
            for j in jobs
        ]

    # -- health transitions --------------------------------------------------
    @staticmethod
    def _mark_success(conn: BrokerConnection) -> None:
        conn.consecutive_failures = 0
        conn.health = HealthState.HEALTHY
        conn.last_success_at = _now()

    @staticmethod
    def _mark_failure(conn: BrokerConnection, error: str) -> None:
        conn.consecutive_failures += 1
        conn.last_failure_at = _now()
        if conn.consecutive_failures >= _DOWN_AFTER:
            conn.health = HealthState.DOWN
        elif conn.consecutive_failures >= _DEGRADED_AFTER:
            conn.health = HealthState.DEGRADED

    @staticmethod
    def _view(conn: BrokerConnection) -> ConnectionView:
        return ConnectionView(
            id=conn.id,
            account_id=conn.account_id,
            platform=conn.platform.value,
            health=conn.health.value,
            enabled=conn.enabled,
            poll_interval_seconds=conn.poll_interval_seconds,
            consecutive_failures=conn.consecutive_failures,
            last_success_at=conn.last_success_at,
            last_failure_at=conn.last_failure_at,
        )


__all__ = ["AdapterFn", "BrokerSyncService"]
