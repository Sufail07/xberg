"""Application ports for the analytics context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import date, datetime
from decimal import Decimal
from typing import NamedTuple

from xberg.modules.analytics.application.dto import AnalyticsFilter


class OverviewRow(NamedTuple):
    total: int
    wins: int
    losses: int
    breakeven: int
    gross_profit: float
    gross_loss: float
    net_pnl: float
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float
    avg_hold_seconds: float


class PnlPointRow(NamedTuple):
    timestamp: datetime
    pnl: Decimal


class CalendarRow(NamedTuple):
    day: date
    net_pnl: float
    trades: int
    wins: int
    losses: int


class HeatRow(NamedTuple):
    weekday: int
    hour: int
    net_pnl: float
    trades: int
    wins: int


class GroupRow(NamedTuple):
    key: str
    label: str
    trades: int
    wins: int
    gross_profit: float
    gross_loss: float
    net_pnl: float


class AnalyticsReadRepository(ABC):
    """Read-only aggregate queries backing the analytics service."""

    @abstractmethod
    async def overview(self, spec: AnalyticsFilter) -> OverviewRow: ...

    @abstractmethod
    async def pnl_series(self, spec: AnalyticsFilter) -> list[PnlPointRow]:
        """Ordered realised P&L points (by entry/exit time) for equity/streaks."""

    @abstractmethod
    async def starting_balance(self, spec: AnalyticsFilter) -> Decimal:
        """Sum of initial balances of the in-scope account(s)."""

    @abstractmethod
    async def calendar(self, spec: AnalyticsFilter) -> list[CalendarRow]: ...

    @abstractmethod
    async def heatmap(self, spec: AnalyticsFilter) -> list[HeatRow]: ...

    @abstractmethod
    async def by_strategy(self, spec: AnalyticsFilter) -> list[GroupRow]: ...

    @abstractmethod
    async def by_instrument(self, spec: AnalyticsFilter) -> list[GroupRow]: ...

    @abstractmethod
    async def account_belongs_to_user(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> bool: ...


__all__ = [
    "AnalyticsReadRepository",
    "CalendarRow",
    "GroupRow",
    "HeatRow",
    "OverviewRow",
    "PnlPointRow",
]
