"""Repository port for the CSV import context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from xberg.modules.csv_import.infrastructure.models import ImportBatch, ImportRow


class ImportRepository(ABC):
    """Persistence for import batches and their staged rows."""

    @abstractmethod
    async def add_batch(self, batch: ImportBatch) -> ImportBatch: ...

    @abstractmethod
    async def get_batch(
        self, user_id: uuid.UUID, batch_id: uuid.UUID
    ) -> ImportBatch | None: ...

    @abstractmethod
    async def list_batches(self, user_id: uuid.UUID) -> list[ImportBatch]: ...

    @abstractmethod
    async def add_rows(self, rows: list[ImportRow]) -> None: ...

    @abstractmethod
    async def get_rows(self, batch_id: uuid.UUID) -> list[ImportRow]: ...

    @abstractmethod
    async def clear_rows(self, batch_id: uuid.UUID) -> None:
        """Delete all staged rows for a batch (used when remapping)."""

    @abstractmethod
    async def account_belongs_to_user(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> bool: ...

    @abstractmethod
    async def flush(self) -> None: ...


__all__ = ["ImportRepository"]
