"""SQLAlchemy implementations for the trading-accounts context."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.modules.subscriptions.infrastructure.models import Plan
from xberg.modules.trading_accounts.application.ports import UNLIMITED, PlanLimitReader
from xberg.modules.trading_accounts.domain.repositories import TradingAccountRepository
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount
from xberg.shared.domain.enums import PlanTier


class SqlAlchemyTradingAccountRepository(TradingAccountRepository):
    """Trading-account persistence backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> TradingAccount | None:
        stmt = select(TradingAccount).where(
            TradingAccount.id == account_id,
            TradingAccount.user_id == user_id,
            TradingAccount.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def list_for_user(self, user_id: uuid.UUID) -> list[TradingAccount]:
        stmt = (
            select(TradingAccount)
            .where(
                TradingAccount.user_id == user_id,
                TradingAccount.deleted_at.is_(None),
            )
            .order_by(TradingAccount.created_at.asc())
        )
        return list((await self._session.scalars(stmt)).all())

    async def count_for_user(self, user_id: uuid.UUID) -> int:
        stmt = select(func.count()).where(
            TradingAccount.user_id == user_id,
            TradingAccount.deleted_at.is_(None),
        )
        return int(await self._session.scalar(stmt) or 0)

    async def add(self, account: TradingAccount) -> TradingAccount:
        self._session.add(account)
        return account

    async def flush(self) -> None:
        await self._session.flush()


class SqlAlchemyPlanLimitReader(PlanLimitReader):
    """Reads a plan tier's account quota from the ``plans`` table.

    Missing/inactive plan rows fall back to the free-tier default of 1 account,
    so the platform fails safe (never grants unlimited by accident).
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def max_accounts(self, tier: PlanTier) -> int:
        stmt = select(Plan.max_accounts).where(Plan.tier == tier, Plan.is_active.is_(True))
        value = await self._session.scalar(stmt)
        if value is None:
            return 1
        return UNLIMITED if value == UNLIMITED else int(value)


__all__ = ["SqlAlchemyPlanLimitReader", "SqlAlchemyTradingAccountRepository"]
