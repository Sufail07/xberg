"""Application-layer DTOs for the trades context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from xberg.shared.domain.enums import (
    TradeDirection,
    TradeSource,
    TradeStatus,
)


@dataclass(slots=True)
class CreateTradeCommand:
    account_id: uuid.UUID
    symbol: str
    direction: TradeDirection
    position_size: Decimal
    entry_price: Decimal | None = None
    exit_price: Decimal | None = None
    entry_time: datetime | None = None
    exit_time: datetime | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    commission: Decimal = Decimal("0")
    swap: Decimal = Decimal("0")
    strategy_id: uuid.UUID | None = None
    status: TradeStatus = TradeStatus.CLOSED
    source: TradeSource = TradeSource.MANUAL
    external_trade_id: str | None = None
    # If provided, overrides the computed net P&L (broker-reported value).
    pnl_override: Decimal | None = None


@dataclass(slots=True)
class UpdateTradeCommand:
    symbol: str | None = None
    direction: TradeDirection | None = None
    position_size: Decimal | None = None
    entry_price: Decimal | None = None
    exit_price: Decimal | None = None
    entry_time: datetime | None = None
    exit_time: datetime | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    commission: Decimal | None = None
    swap: Decimal | None = None
    strategy_id: uuid.UUID | None = None
    status: TradeStatus | None = None


@dataclass(slots=True)
class TradeView:
    id: uuid.UUID
    account_id: uuid.UUID
    strategy_id: uuid.UUID | None
    symbol: str
    direction: TradeDirection
    status: TradeStatus
    source: TradeSource
    entry_price: Decimal | None
    exit_price: Decimal | None
    entry_time: datetime | None
    exit_time: datetime | None
    position_size: Decimal
    stop_loss: Decimal | None
    take_profit: Decimal | None
    pnl: Decimal
    commission: Decimal
    swap: Decimal
    r_multiple: Decimal | None
    external_trade_id: str | None
    hold_duration_seconds: float | None
    created_at: datetime


@dataclass(slots=True)
class TradeStats:
    total: int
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
    total_commission: float


@dataclass(slots=True)
class BulkImportResult:
    created: int
    duplicates: int
    created_ids: list[uuid.UUID]


__all__ = [
    "BulkImportResult",
    "CreateTradeCommand",
    "TradeStats",
    "TradeView",
    "UpdateTradeCommand",
]
