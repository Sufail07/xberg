"""SQLAlchemy implementation of the import repository."""

from __future__ import annotations

import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.modules.csv_import.domain.repositories import ImportRepository
from xberg.modules.csv_import.infrastructure.models import ImportBatch, ImportRow
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount


class SqlAlchemyImportRepository(ImportRepository):
    """Import batch/row persistence backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_batch(self, batch: ImportBatch) -> ImportBatch:
        self._session.add(batch)
        return batch

    async def get_batch(
        self, user_id: uuid.UUID, batch_id: uuid.UUID
    ) -> ImportBatch | None:
        stmt = select(ImportBatch).where(
            ImportBatch.id == batch_id, ImportBatch.user_id == user_id
        )
        return await self._session.scalar(stmt)

    async def list_batches(self, user_id: uuid.UUID) -> list[ImportBatch]:
        stmt = (
            select(ImportBatch)
            .where(ImportBatch.user_id == user_id)
            .order_by(ImportBatch.created_at.desc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def add_rows(self, rows: list[ImportRow]) -> None:
        self._session.add_all(rows)

    async def get_rows(self, batch_id: uuid.UUID) -> list[ImportRow]:
        stmt = (
            select(ImportRow)
            .where(ImportRow.batch_id == batch_id)
            .order_by(ImportRow.row_number.asc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def clear_rows(self, batch_id: uuid.UUID) -> None:
        await self._session.execute(
            delete(ImportRow).where(ImportRow.batch_id == batch_id)
        )

    async def account_belongs_to_user(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> bool:
        stmt = select(func.count()).where(
            TradingAccount.id == account_id,
            TradingAccount.user_id == user_id,
            TradingAccount.deleted_at.is_(None),
        )
        return bool(await self._session.scalar(stmt))

    async def flush(self) -> None:
        await self._session.flush()


__all__ = ["SqlAlchemyImportRepository"]
