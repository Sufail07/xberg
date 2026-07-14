"""SQLAlchemy implementations for the journal context."""

from __future__ import annotations

import uuid

from sqlalchemy import delete, func, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.modules.journal.domain.repositories import JournalRepository, TagRepository
from xberg.modules.journal.infrastructure.models import JournalEntry, Tag, TradeTag
from xberg.modules.trades.infrastructure.models import Trade


async def _trade_owned(session: AsyncSession, user_id: uuid.UUID, trade_id: uuid.UUID) -> bool:
    stmt = select(func.count()).where(
        Trade.id == trade_id,
        Trade.user_id == user_id,
        Trade.deleted_at.is_(None),
    )
    return bool(await session.scalar(stmt))


class SqlAlchemyJournalRepository(JournalRepository):
    """Journal-entry persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_trade(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> JournalEntry | None:
        stmt = select(JournalEntry).where(
            JournalEntry.trade_id == trade_id,
            JournalEntry.user_id == user_id,
            JournalEntry.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def get(self, user_id: uuid.UUID, entry_id: uuid.UUID) -> JournalEntry | None:
        stmt = select(JournalEntry).where(
            JournalEntry.id == entry_id,
            JournalEntry.user_id == user_id,
            JournalEntry.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def trade_belongs_to_user(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> bool:
        return await _trade_owned(self._session, user_id, trade_id)

    async def add(self, entry: JournalEntry) -> JournalEntry:
        self._session.add(entry)
        return entry

    async def flush(self) -> None:
        await self._session.flush()


class SqlAlchemyTagRepository(TagRepository):
    """Tag persistence and trade-tag association management."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_for_user(self, user_id: uuid.UUID) -> list[Tag]:
        stmt = (
            select(Tag)
            .where(Tag.user_id == user_id)
            .order_by(Tag.category.nullslast(), Tag.name.asc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def get(self, user_id: uuid.UUID, tag_id: uuid.UUID) -> Tag | None:
        stmt = select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id)
        return await self._session.scalar(stmt)

    async def get_by_name(self, user_id: uuid.UUID, name: str) -> Tag | None:
        stmt = select(Tag).where(
            Tag.user_id == user_id, func.lower(Tag.name) == name.lower()
        )
        return await self._session.scalar(stmt)

    async def add(self, tag: Tag) -> Tag:
        self._session.add(tag)
        return tag

    async def delete(self, tag: Tag) -> None:
        # Association rows cascade via FK ON DELETE CASCADE.
        await self._session.delete(tag)

    async def tags_for_trade(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> list[Tag]:
        stmt = (
            select(Tag)
            .join(TradeTag, TradeTag.tag_id == Tag.id)
            .where(TradeTag.trade_id == trade_id, Tag.user_id == user_id)
            .order_by(Tag.name.asc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def set_trade_tags(self, trade_id: uuid.UUID, tag_ids: list[uuid.UUID]) -> None:
        # Replace-all semantics: clear then re-insert the requested set.
        await self._session.execute(
            delete(TradeTag).where(TradeTag.trade_id == trade_id)
        )
        if tag_ids:
            await self._session.execute(
                insert(TradeTag),
                [{"trade_id": trade_id, "tag_id": tid} for tid in dict.fromkeys(tag_ids)],
            )

    async def trade_belongs_to_user(
        self, user_id: uuid.UUID, trade_id: uuid.UUID
    ) -> bool:
        return await _trade_owned(self._session, user_id, trade_id)

    async def flush(self) -> None:
        await self._session.flush()


__all__ = ["SqlAlchemyJournalRepository", "SqlAlchemyTagRepository"]
