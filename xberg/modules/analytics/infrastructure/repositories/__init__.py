"""SQLAlchemy read repository for analytics aggregations.

All heavy lifting happens DB-side (GROUP BY, date_trunc, extract) so only small
aggregate result sets cross the wire. Only closed trades with a P&L-bearing
timestamp participate. A shared ``_conditions`` builder keeps every query scoped
to the user + optional account/strategy/date filters.
"""

from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import Date, Integer, String, case, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.elements import ColumnElement

from xberg.modules.analytics.application.dto import AnalyticsFilter
from xberg.modules.analytics.application.ports import (
    AnalyticsReadRepository,
    CalendarRow,
    GroupRow,
    HeatRow,
    OverviewRow,
    PnlPointRow,
)
from xberg.modules.strategies.infrastructure.models import Strategy
from xberg.modules.trades.infrastructure.models import Trade
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount

# Timestamp used for time-bucketing: prefer exit time, fall back to entry time.
_TS = func.coalesce(Trade.exit_time, Trade.entry_time)


class SqlAlchemyAnalyticsReadRepository(AnalyticsReadRepository):
    """Read-only analytics queries backed by SQLAlchemy / Postgres."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _conditions(spec: AnalyticsFilter) -> list[ColumnElement[bool]]:
        conds: list[ColumnElement[bool]] = [
            Trade.user_id == spec.user_id,
            Trade.deleted_at.is_(None),
        ]
        if spec.account_id is not None:
            conds.append(Trade.account_id == spec.account_id)
        if spec.strategy_id is not None:
            conds.append(Trade.strategy_id == spec.strategy_id)
        if spec.date_from is not None:
            conds.append(_TS >= spec.date_from)
        if spec.date_to is not None:
            conds.append(_TS <= spec.date_to)
        return conds

    async def overview(self, spec: AnalyticsFilter) -> OverviewRow:
        conds = self._conditions(spec)
        is_win = Trade.pnl > 0
        is_loss = Trade.pnl < 0
        hold = func.extract("epoch", Trade.exit_time - Trade.entry_time)
        stmt = select(
            func.count(),
            func.coalesce(func.sum(case((is_win, 1), else_=0)), 0),
            func.coalesce(func.sum(case((is_loss, 1), else_=0)), 0),
            func.coalesce(func.sum(case((Trade.pnl == 0, 1), else_=0)), 0),
            func.coalesce(func.sum(case((is_win, Trade.pnl), else_=0)), 0),
            func.coalesce(func.sum(case((is_loss, Trade.pnl), else_=0)), 0),
            func.coalesce(func.sum(Trade.pnl), 0),
            func.coalesce(func.avg(case((is_win, Trade.pnl))), 0),
            func.coalesce(func.avg(case((is_loss, Trade.pnl))), 0),
            func.coalesce(func.max(Trade.pnl), 0),
            func.coalesce(func.min(Trade.pnl), 0),
            func.coalesce(func.avg(hold), 0),
        ).where(*conds)
        r = (await self._session.execute(stmt)).one()
        return OverviewRow(
            total=int(r[0]),
            wins=int(r[1]),
            losses=int(r[2]),
            breakeven=int(r[3]),
            gross_profit=float(r[4]),
            gross_loss=float(r[5]),
            net_pnl=float(r[6]),
            avg_win=float(r[7]),
            avg_loss=float(r[8]),
            largest_win=float(r[9]),
            largest_loss=float(r[10]),
            avg_hold_seconds=float(r[11]),
        )

    async def pnl_series(self, spec: AnalyticsFilter) -> list[PnlPointRow]:
        conds = self._conditions(spec)
        stmt = (
            select(_TS.label("ts"), Trade.pnl)
            .where(*conds, _TS.isnot(None))
            .order_by(_TS.asc(), Trade.created_at.asc())
        )
        rows = (await self._session.execute(stmt)).all()
        return [PnlPointRow(timestamp=row.ts, pnl=row.pnl) for row in rows]

    async def starting_balance(self, spec: AnalyticsFilter) -> Decimal:
        conds = [
            TradingAccount.user_id == spec.user_id,
            TradingAccount.deleted_at.is_(None),
        ]
        if spec.account_id is not None:
            conds.append(TradingAccount.id == spec.account_id)
        stmt = select(func.coalesce(func.sum(TradingAccount.initial_balance), 0)).where(*conds)
        return Decimal(str(await self._session.scalar(stmt) or 0))

    async def calendar(self, spec: AnalyticsFilter) -> list[CalendarRow]:
        conds = self._conditions(spec)
        day = func.date_trunc("day", _TS)
        stmt = (
            select(
                cast(day, Date).label("day"),
                func.coalesce(func.sum(Trade.pnl), 0),
                func.count(),
                func.coalesce(func.sum(case((Trade.pnl > 0, 1), else_=0)), 0),
                func.coalesce(func.sum(case((Trade.pnl < 0, 1), else_=0)), 0),
            )
            .where(*conds, _TS.isnot(None))
            .group_by(day)
            .order_by(day.asc())
        )
        rows = (await self._session.execute(stmt)).all()
        return [
            CalendarRow(
                day=row[0], net_pnl=float(row[1]), trades=int(row[2]),
                wins=int(row[3]), losses=int(row[4]),
            )
            for row in rows
        ]

    async def heatmap(self, spec: AnalyticsFilter) -> list[HeatRow]:
        conds = self._conditions(spec)
        # Postgres DOW: 0=Sunday..6=Saturday → remap to 0=Monday..6=Sunday.
        raw_dow = func.extract("dow", _TS)
        weekday = cast(func.mod(cast(raw_dow, Integer) + 6, 7), Integer)
        hour = cast(func.extract("hour", _TS), Integer)
        stmt = (
            select(
                weekday.label("weekday"),
                hour.label("hour"),
                func.coalesce(func.sum(Trade.pnl), 0),
                func.count(),
                func.coalesce(func.sum(case((Trade.pnl > 0, 1), else_=0)), 0),
            )
            .where(*conds, _TS.isnot(None))
            .group_by("weekday", "hour")
            .order_by("weekday", "hour")
        )
        rows = (await self._session.execute(stmt)).all()
        return [
            HeatRow(
                weekday=int(row[0]), hour=int(row[1]), net_pnl=float(row[2]),
                trades=int(row[3]), wins=int(row[4]),
            )
            for row in rows
        ]

    async def by_strategy(self, spec: AnalyticsFilter) -> list[GroupRow]:
        conds = self._conditions(spec)
        stmt = (
            select(
                cast(Trade.strategy_id, String).label("key"),
                func.coalesce(Strategy.name, "Unassigned").label("label"),
                func.count(),
                func.coalesce(func.sum(case((Trade.pnl > 0, 1), else_=0)), 0),
                func.coalesce(func.sum(case((Trade.pnl > 0, Trade.pnl), else_=0)), 0),
                func.coalesce(func.sum(case((Trade.pnl < 0, Trade.pnl), else_=0)), 0),
                func.coalesce(func.sum(Trade.pnl), 0),
            )
            .outerjoin(Strategy, Strategy.id == Trade.strategy_id)
            .where(*conds)
            .group_by(Trade.strategy_id, Strategy.name)
            .order_by(func.sum(Trade.pnl).desc())
        )
        return self._to_group_rows(await self._session.execute(stmt))

    async def by_instrument(self, spec: AnalyticsFilter) -> list[GroupRow]:
        conds = self._conditions(spec)
        stmt = (
            select(
                Trade.symbol.label("key"),
                Trade.symbol.label("label"),
                func.count(),
                func.coalesce(func.sum(case((Trade.pnl > 0, 1), else_=0)), 0),
                func.coalesce(func.sum(case((Trade.pnl > 0, Trade.pnl), else_=0)), 0),
                func.coalesce(func.sum(case((Trade.pnl < 0, Trade.pnl), else_=0)), 0),
                func.coalesce(func.sum(Trade.pnl), 0),
            )
            .where(*conds)
            .group_by(Trade.symbol)
            .order_by(func.sum(Trade.pnl).desc())
        )
        return self._to_group_rows(await self._session.execute(stmt))

    async def account_belongs_to_user(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> bool:
        stmt = select(func.count()).where(
            TradingAccount.id == account_id,
            TradingAccount.user_id == user_id,
            TradingAccount.deleted_at.is_(None),
        )
        return bool(await self._session.scalar(stmt))

    @staticmethod
    def _to_group_rows(result: object) -> list[GroupRow]:
        rows = result.all()  # type: ignore[attr-defined]
        return [
            GroupRow(
                key=str(row[0]) if row[0] is not None else "unassigned",
                label=row[1],
                trades=int(row[2]),
                wins=int(row[3]),
                gross_profit=float(row[4]),
                gross_loss=float(row[5]),
                net_pnl=float(row[6]),
            )
            for row in rows
        ]


__all__ = ["SqlAlchemyAnalyticsReadRepository"]
