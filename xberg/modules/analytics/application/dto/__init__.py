"""Application-layer DTOs and filter for the analytics context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(slots=True)
class AnalyticsFilter:
    """Scope for an analytics query. ``account_id`` None = across all accounts."""

    user_id: uuid.UUID
    account_id: uuid.UUID | None = None
    strategy_id: uuid.UUID | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None

    def cache_key(self, metric: str) -> str:
        parts = [
            "analytics",
            str(self.user_id),
            metric,
            str(self.account_id or "all"),
            str(self.strategy_id or "all"),
            self.date_from.isoformat() if self.date_from else "-",
            self.date_to.isoformat() if self.date_to else "-",
        ]
        return ":".join(parts)

    @property
    def user_prefix(self) -> str:
        return f"analytics:{self.user_id}:"


@dataclass(slots=True)
class OverviewStats:
    total_trades: int
    wins: int
    losses: int
    breakeven: int
    win_rate: float
    net_pnl: float
    gross_profit: float
    gross_loss: float
    profit_factor: float | None
    expectancy: float
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float
    avg_hold_seconds: float
    current_streak: int
    longest_win_streak: int
    longest_loss_streak: int
    max_drawdown: float
    max_drawdown_pct: float


@dataclass(slots=True)
class EquityCurvePoint:
    timestamp: datetime
    equity: float
    drawdown: float
    drawdown_pct: float


@dataclass(slots=True)
class EquityCurveDTO:
    starting_balance: float
    ending_balance: float
    max_drawdown: float
    max_drawdown_pct: float
    longest_drawdown_seconds: float
    points: list[EquityCurvePoint] = field(default_factory=list)


@dataclass(slots=True)
class CalendarDay:
    day: date
    net_pnl: float
    trades: int
    wins: int
    losses: int


@dataclass(slots=True)
class HeatCell:
    """A cell in a day-of-week × hour-of-day performance heatmap."""

    weekday: int  # 0 = Monday
    hour: int  # 0-23
    net_pnl: float
    trades: int
    win_rate: float


@dataclass(slots=True)
class BreakdownRow:
    """A per-group performance row (by strategy or by instrument)."""

    key: str
    label: str
    trades: int
    wins: int
    win_rate: float
    net_pnl: float
    profit_factor: float | None


__all__ = [
    "AnalyticsFilter",
    "BreakdownRow",
    "CalendarDay",
    "EquityCurveDTO",
    "EquityCurvePoint",
    "HeatCell",
    "OverviewStats",
]
