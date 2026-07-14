"""Repository port for the broker-sync context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from xberg.modules.broker_sync.infrastructure.models import BrokerConnection, SyncJob


class BrokerSyncRepository(ABC):
    """Persistence for broker connections and sync jobs."""

    @abstractmethod
    async def get_connection(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> BrokerConnection | None: ...

    @abstractmethod
    async def get_connection_by_account(
        self, account_id: uuid.UUID
    ) -> BrokerConnection | None: ...

    @abstractmethod
    async def get_connection_for_sync(
        self, connection_id: uuid.UUID
    ) -> BrokerConnection | None:
        """Load a connection by id irrespective of user (worker context)."""

    @abstractmethod
    async def list_connections(self, user_id: uuid.UUID) -> list[BrokerConnection]: ...

    @abstractmethod
    async def list_due_connection_ids(self, limit: int = 500) -> list[uuid.UUID]:
        """Return ids of enabled connections whose next poll is due."""

    @abstractmethod
    async def add_connection(self, connection: BrokerConnection) -> BrokerConnection: ...

    @abstractmethod
    async def accounts_needing_connection(
        self, user_id: uuid.UUID
    ) -> list[tuple[uuid.UUID, str]]:
        """Return (account_id, platform) for sync accounts lacking a connection."""

    @abstractmethod
    async def add_job(self, job: SyncJob) -> SyncJob: ...

    @abstractmethod
    async def list_jobs(
        self, connection_id: uuid.UUID, limit: int = 50
    ) -> list[SyncJob]: ...

    @abstractmethod
    async def account_credentials(
        self, account_id: uuid.UUID
    ) -> dict[str, str] | None:
        """Return the decrypted broker credentials for an account (or None)."""

    @abstractmethod
    async def account_owner(self, account_id: uuid.UUID) -> uuid.UUID | None:
        """Return the user id that owns an account (worker context)."""

    @abstractmethod
    async def update_account_balance(
        self, account_id: uuid.UUID, balance: object
    ) -> None: ...

    @abstractmethod
    async def owns_connection(
        self, user_id: uuid.UUID, connection_id: uuid.UUID
    ) -> bool: ...

    @abstractmethod
    async def flush(self) -> None: ...


__all__ = ["BrokerSyncRepository"]
