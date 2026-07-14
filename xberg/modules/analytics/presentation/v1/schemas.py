"""Pydantic schemas for the analytics API."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class OverviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class EquityCurvePointResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    timestamp: datetime
    equity: float
    drawdown: float
    drawdown_pct: float


class EquityCurveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    starting_balance: float
    ending_balance: float
    max_drawdown: float
    max_drawdown_pct: float
    longest_drawdown_seconds: float
    points: list[EquityCurvePointResponse]


class CalendarDayResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    day: date
    net_pnl: float
    trades: int
    wins: int
    losses: int


class HeatCellResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    weekday: int
    hour: int
    net_pnl: float
    trades: int
    win_rate: float


class BreakdownRowResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    label: str
    trades: int
    wins: int
    win_rate: float
    net_pnl: float
    profit_factor: float | None


__all__ = [
    "BreakdownRowResponse",
    "CalendarDayResponse",
    "EquityCurvePointResponse",
    "EquityCurveResponse",
    "HeatCellResponse",
    "OverviewResponse",
]
