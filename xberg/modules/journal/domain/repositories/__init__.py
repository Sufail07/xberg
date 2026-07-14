"""Repository ports for the journal context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from xberg.modules.journal.infrastructure.models import JournalEntry, Tag


class JournalRepository(ABC):
    """Persistence for journal entries (one per trade)."""

    @abstractmethod
    async def get_by_trade(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> JournalEntry | None: ...

    @abstractmethod
    async def get(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> JournalEntry | None: ...

    @abstractmethod
    async def trade_belongs_to_user(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> bool: ...

    @abstractmethod
    async def add(self, entry: JournalEntry) -> JournalEntry: ...

    @abstractmethod
    async def flush(self) -> None: ...


class TagRepository(ABC):
    """Persistence for tags and their association with trades."""

    @abstractmethod
    async def list_for_user(self, user_id: uuid.UUID) -> list[Tag]: ...

    @abstractmethod
    async def get(self, user_id: uuid.UUID, tag_id: uuid.UUID) -> Tag | None: ...

    @abstractmethod
    async def get_by_name(self, user_id: uuid.UUID, name: str) -> Tag | None: ...

    @abstractmethod
    async def add(self, tag: Tag) -> Tag: ...

    @abstractmethod
    async def delete(self, tag: Tag) -> None: ...

    @abstractmethod
    async def tags_for_trade(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> list[Tag]: ...

    @abstractmethod
    async def set_trade_tags(
        self, trade_id: uuid.UUID, tag_ids: list[uuid.UUID]
    ) -> None:
        """Replace the set of tags attached to a trade (idempotent)."""

    @abstractmethod
    async def trade_belongs_to_user(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> bool: ...

    @abstractmethod
    async def flush(self) -> None: ...


__all__ = ["JournalRepository", "TagRepository"]
