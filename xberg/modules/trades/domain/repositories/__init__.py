"""Repository port and query specification for the trades context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

from xberg.core.pagination import PageParams, SortField
from xberg.modules.trades.infrastructure.models import Trade
from xberg.shared.domain.enums import TradeDirection, TradeSource, TradeStatus


@dataclass(slots=True)
class TradeFilter:
    """Filter specification for querying a user's trades.

    All fields are optional and AND-combined. ``search`` matches the symbol
    (case-insensitive substring).
    """

    user_id: uuid.UUID
    account_id: uuid.UUID | None = None
    strategy_id: uuid.UUID | None = None
    symbol: str | None = None
    direction: TradeDirection | None = None
    status: TradeStatus | None = None
    source: TradeSource | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    outcome: str | None = None  # "win" | "loss" | "breakeven"
    search: str | None = None
    sort: list[SortField] = field(default_factory=list)


@dataclass(slots=True)
class TradeAggregates:
    """Aggregate statistics over a filtered trade set."""

    total: int
    wins: int
    losses: int
    breakeven: int
    gross_profit: float
    gross_loss: float
    net_pnl: float
    total_commission: float
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float


class TradeRepository(ABC):
    """Persistence and query operations for :class:`Trade`."""

    @abstractmethod
    async def get(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> Trade | None: ...

    @abstractmethod
    async def get_by_external_id(
        self, account_id: uuid.UUID, external_trade_id: str
    ) -> Trade | None: ...

    @abstractmethod
    async def list(self, spec: TradeFilter, page: PageParams) -> tuple[list[Trade], int]:
        """Return a page of trades matching ``spec`` and the total count."""

    @abstractmethod
    async def aggregates(self, spec: TradeFilter) -> TradeAggregates:
        """Compute aggregate statistics over the filtered set (DB-side)."""

    @abstractmethod
    async def account_belongs_to_user(
        self, user_id: uuid.UUID, account_id: uuid.UUID
    ) -> bool: ...

    @abstractmethod
    async def add(self, trade: Trade) -> Trade: ...

    @abstractmethod
    async def flush(self) -> None: ...


__all__ = ["TradeAggregates", "TradeFilter", "TradeRepository"]
