"""AnalyticsService — computes cached analytics from the trade record.

Uses a cache-aside strategy over the :class:`Cache` port: each metric is keyed by
the filter scope and cached with a short TTL. The cache is fail-open, so a Redis
outage only costs recomputation. Heavy aggregation is delegated to the read
repository (DB-side); equity curve, drawdown and streaks come from the pure
domain calculators.
"""

from __future__ import annotations

import uuid
from dataclasses import asdict

from xberg.core.cache import Cache
from xberg.modules.analytics.application.dto import (
    AnalyticsFilter,
    BreakdownRow,
    CalendarDay,
    EquityCurveDTO,
    EquityCurvePoint,
    HeatCell,
    OverviewStats,
)
from xberg.modules.analytics.application.ports import (
    AnalyticsReadRepository,
    GroupRow,
)
from xberg.modules.analytics.domain.services import (
    EquityCurveCalculator,
    PnlPoint,
    StreakCalculator,
)
from xberg.modules.trading_accounts.domain.exceptions import (
    TradingAccountNotFoundError,
)

_ANALYTICS_TTL = 120  # 2 minutes — dashboards refresh often; keep it fresh-ish


class AnalyticsService:
    """Application service producing dashboard analytics."""

    def __init__(self, *, repo: AnalyticsReadRepository, cache: Cache) -> None:
        self._repo = repo
        self._cache = cache

    async def _guard_scope(self, spec: AnalyticsFilter) -> None:
        if spec.account_id is not None and not await self._repo.account_belongs_to_user(
            spec.user_id, spec.account_id
        ):
            raise TradingAccountNotFoundError()

    # -- Overview ------------------------------------------------------------
    async def overview(self, spec: AnalyticsFilter) -> OverviewStats:
        await self._guard_scope(spec)
        cached = await self._cache.get(spec.cache_key("overview"))
        if cached is not None:
            return OverviewStats(**cached)

        row = await self._repo.overview(spec)
        series = await self._repo.pnl_series(spec)
        pnls = [p.pnl for p in series]
        streaks = StreakCalculator.compute(pnls)
        equity = EquityCurveCalculator.build(
            [PnlPoint(p.timestamp, p.pnl) for p in series],
            await self._repo.starting_balance(spec),
        )
        dd = equity.drawdown

        win_rate = (row.wins / row.total * 100) if row.total else 0.0
        profit_factor = (
            row.gross_profit / abs(row.gross_loss) if row.gross_loss != 0 else None
        )
        expectancy = (row.net_pnl / row.total) if row.total else 0.0

        stats = OverviewStats(
            total_trades=row.total,
            wins=row.wins,
            losses=row.losses,
            breakeven=row.breakeven,
            win_rate=round(win_rate, 2),
            net_pnl=round(row.net_pnl, 2),
            gross_profit=round(row.gross_profit, 2),
            gross_loss=round(row.gross_loss, 2),
            profit_factor=round(profit_factor, 2) if profit_factor is not None else None,
            expectancy=round(expectancy, 2),
            avg_win=round(row.avg_win, 2),
            avg_loss=round(row.avg_loss, 2),
            largest_win=round(row.largest_win, 2),
            largest_loss=round(row.largest_loss, 2),
            avg_hold_seconds=round(row.avg_hold_seconds, 2),
            current_streak=streaks.current_streak,
            longest_win_streak=streaks.longest_win_streak,
            longest_loss_streak=streaks.longest_loss_streak,
            max_drawdown=float(dd.max_drawdown) if dd else 0.0,
            max_drawdown_pct=dd.max_drawdown_pct if dd else 0.0,
        )
        await self._cache.set(spec.cache_key("overview"), asdict(stats), ttl=_ANALYTICS_TTL)
        return stats

    # -- Equity curve --------------------------------------------------------
    async def equity_curve(self, spec: AnalyticsFilter) -> EquityCurveDTO:
        await self._guard_scope(spec)
        series = await self._repo.pnl_series(spec)
        result = EquityCurveCalculator.build(
            [PnlPoint(p.timestamp, p.pnl) for p in series],
            await self._repo.starting_balance(spec),
        )
        dd = result.drawdown
        return EquityCurveDTO(
            starting_balance=float(result.starting_balance),
            ending_balance=float(result.ending_balance),
            max_drawdown=float(dd.max_drawdown) if dd else 0.0,
            max_drawdown_pct=dd.max_drawdown_pct if dd else 0.0,
            longest_drawdown_seconds=dd.longest_drawdown_seconds if dd else 0.0,
            points=[
                EquityCurvePoint(
                    timestamp=pt.timestamp,
                    equity=float(pt.equity),
                    drawdown=float(pt.drawdown),
                    drawdown_pct=pt.drawdown_pct,
                )
                for pt in result.points
            ],
        )

    # -- Calendar ------------------------------------------------------------
    async def calendar(self, spec: AnalyticsFilter) -> list[CalendarDay]:
        await self._guard_scope(spec)
        rows = await self._repo.calendar(spec)
        return [
            CalendarDay(
                day=r.day,
                net_pnl=round(r.net_pnl, 2),
                trades=r.trades,
                wins=r.wins,
                losses=r.losses,
            )
            for r in rows
        ]

    # -- Heatmap -------------------------------------------------------------
    async def heatmap(self, spec: AnalyticsFilter) -> list[HeatCell]:
        await self._guard_scope(spec)
        rows = await self._repo.heatmap(spec)
        return [
            HeatCell(
                weekday=r.weekday,
                hour=r.hour,
                net_pnl=round(r.net_pnl, 2),
                trades=r.trades,
                win_rate=round((r.wins / r.trades * 100) if r.trades else 0.0, 2),
            )
            for r in rows
        ]

    # -- Breakdowns ----------------------------------------------------------
    async def by_strategy(self, spec: AnalyticsFilter) -> list[BreakdownRow]:
        await self._guard_scope(spec)
        return self._to_breakdown(await self._repo.by_strategy(spec))

    async def by_instrument(self, spec: AnalyticsFilter) -> list[BreakdownRow]:
        await self._guard_scope(spec)
        return self._to_breakdown(await self._repo.by_instrument(spec))

    async def invalidate_user(self, user_id: uuid.UUID) -> None:
        """Drop all cached analytics for a user (called on trade mutations)."""
        await self._cache.delete_prefix(f"analytics:{user_id}:")

    # -- helpers -------------------------------------------------------------
    @staticmethod
    def _to_breakdown(rows: list[GroupRow]) -> list[BreakdownRow]:
        out: list[BreakdownRow] = []
        for r in rows:
            win_rate = (r.wins / r.trades * 100) if r.trades else 0.0
            pf = r.gross_profit / abs(r.gross_loss) if r.gross_loss != 0 else None
            out.append(
                BreakdownRow(
                    key=r.key,
                    label=r.label,
                    trades=r.trades,
                    wins=r.wins,
                    win_rate=round(win_rate, 2),
                    net_pnl=round(r.net_pnl, 2),
                    profit_factor=round(pf, 2) if pf is not None else None,
                )
            )
        return out


__all__ = ["AnalyticsService"]
