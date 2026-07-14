"""SQLAlchemy implementation of the trades repository.

Builds filter/sort/pagination dynamically from :class:`TradeFilter`, and computes
aggregate statistics in a single DB-side query (no row transfer) for the stats
endpoint. Sorting is whitelisted upstream (``SortParams``), so column lookup here
is safe.
"""

from __future__ import annotations

import uuid

from sqlalchemy import Select, case, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import ColumnElement

from xberg.core.pagination import PageParams
from xberg.modules.trades.domain.repositories import (
    TradeAggregates,
    TradeFilter,
    TradeRepository,
)
from xberg.modules.trades.infrastructure.models import Trade
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount

# Columns permitted for sorting (mirrors the API's SortParams allowlist).
_SORTABLE = {
    "entry_time": Trade.entry_time,
    "exit_time": Trade.exit_time,
    "created_at": Trade.created_at,
    "pnl": Trade.pnl,
    "symbol": Trade.symbol,
    "position_size": Trade.position_size,
    "r_multiple": Trade.r_multiple,
}


class SqlAlchemyTradeRepository(TradeRepository):
    """Trade persistence and querying backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> Trade | None:
        stmt = select(Trade).where(
            Trade.id == trade_id,
            Trade.user_id == user_id,
            Trade.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def get_by_external_id(
        self, account_id: uuid.UUID, external_trade_id: str
    ) -> Trade | None:
        stmt = select(Trade).where(
            Trade.account_id == account_id,
            Trade.external_trade_id == external_trade_id,
            Trade.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def list(self, spec: TradeFilter, page: PageParams) -> tuple[list[Trade], int]:
        conditions = self._conditions(spec)

        count_stmt = select(func.count()).select_from(Trade).where(*conditions)
        total = int(await self._session.scalar(count_stmt) or 0)

        stmt: Select[tuple[Trade]] = select(Trade).where(*conditions)
        stmt = self._apply_sort(stmt, spec)
        stmt = stmt.offset(page.offset).limit(page.limit)
        rows = list((await self._session.scalars(stmt)).all())
        return rows, total

    async def aggregates(self, spec: TradeFilter) -> TradeAggregates:
        conditions = self._conditions(spec)
        is_win = Trade.pnl > 0
        is_loss = Trade.pnl < 0
        is_be = Trade.pnl == 0

        stmt = select(
            func.count().label("total"),
            func.coalesce(func.sum(case((is_win, 1), else_=0)), 0).label("wins"),
            func.coalesce(func.sum(case((is_loss, 1), else_=0)), 0).label("losses"),
            func.coalesce(func.sum(case((is_be, 1), else_=0)), 0).label("breakeven"),
            func.coalesce(func.sum(case((is_win, Trade.pnl), else_=0)), 0).label("gross_profit"),
            func.coalesce(func.sum(case((is_loss, Trade.pnl), else_=0)), 0).label("gross_loss"),
            func.coalesce(func.sum(Trade.pnl), 0).label("net_pnl"),
            func.coalesce(func.sum(Trade.commission), 0).label("total_commission"),
            func.coalesce(func.avg(case((is_win, Trade.pnl))), 0).label("avg_win"),
            func.coalesce(func.avg(case((is_loss, Trade.pnl))), 0).label("avg_loss"),
            func.coalesce(func.max(Trade.pnl), 0).label("largest_win"),
            func.coalesce(func.min(Trade.pnl), 0).label("largest_loss"),
        ).where(*conditions)

        row = (await self._session.execute(stmt)).one()
        return TradeAggregates(
            total=int(row.total),
            wins=int(row.wins),
            losses=int(row.losses),
            breakeven=int(row.breakeven),
            gross_profit=float(row.gross_profit),
            gross_loss=float(row.gross_loss),
            net_pnl=float(row.net_pnl),
            total_commission=float(row.total_commission),
            avg_win=float(row.avg_win),
            avg_loss=float(row.avg_loss),
            largest_win=float(row.largest_win),
            largest_loss=float(row.largest_loss),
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

    async def add(self, trade: Trade) -> Trade:
        self._session.add(trade)
        return trade

    async def flush(self) -> None:
        await self._session.flush()

    # -- query construction --------------------------------------------------
    @staticmethod
    def _conditions(spec: TradeFilter) -> list[ColumnElement[bool]]:
        conds: list[ColumnElement[bool]] = [
            Trade.user_id == spec.user_id,
            Trade.deleted_at.is_(None),
        ]
        if spec.account_id is not None:
            conds.append(Trade.account_id == spec.account_id)
        if spec.strategy_id is not None:
            conds.append(Trade.strategy_id == spec.strategy_id)
        if spec.symbol is not None:
            conds.append(Trade.symbol == spec.symbol.upper())
        if spec.direction is not None:
            conds.append(Trade.direction == spec.direction)
        if spec.status is not None:
            conds.append(Trade.status == spec.status)
        if spec.source is not None:
            conds.append(Trade.source == spec.source)
        if spec.date_from is not None:
            conds.append(Trade.entry_time >= spec.date_from)
        if spec.date_to is not None:
            conds.append(Trade.entry_time <= spec.date_to)
        if spec.outcome == "win":
            conds.append(Trade.pnl > 0)
        elif spec.outcome == "loss":
            conds.append(Trade.pnl < 0)
        elif spec.outcome == "breakeven":
            conds.append(Trade.pnl == 0)
        if spec.search:
            conds.append(Trade.symbol.ilike(f"%{spec.search.strip()}%"))
        return conds

    @staticmethod
    def _apply_sort(stmt: Select[tuple[Trade]], spec: TradeFilter) -> Select[tuple[Trade]]:
        order_by = []
        for sf in spec.sort:
            column = _SORTABLE.get(sf.field)
            if column is None:
                continue
            order_by.append(column.desc() if sf.descending else column.asc())
        if not order_by:
            order_by = [Trade.entry_time.desc().nullslast(), Trade.created_at.desc()]
        return stmt.order_by(*order_by)


__all__ = ["SqlAlchemyTradeRepository"]
