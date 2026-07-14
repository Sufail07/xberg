"""Pydantic schemas for the trades API."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from xberg.shared.domain.enums import TradeDirection, TradeSource, TradeStatus


class CreateTradeRequest(BaseModel):
    account_id: uuid.UUID
    symbol: str = Field(min_length=1, max_length=64)
    direction: TradeDirection
    position_size: Decimal = Field(ge=0)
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
    pnl_override: Decimal | None = Field(
        default=None, description="Override computed net P&L with a broker-reported value."
    )


class UpdateTradeRequest(BaseModel):
    symbol: str | None = Field(default=None, min_length=1, max_length=64)
    direction: TradeDirection | None = None
    position_size: Decimal | None = Field(default=None, ge=0)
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


class TradeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class TradeStatsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class MessageResponse(BaseModel):
    message: str


__all__ = [
    "CreateTradeRequest",
    "MessageResponse",
    "TradeResponse",
    "TradeStatsResponse",
    "UpdateTradeRequest",
]
