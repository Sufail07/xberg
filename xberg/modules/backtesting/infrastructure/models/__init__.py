"""Backtesting models — sessions and simulated trades.

A :class:`BacktestSession` is a named run over a symbol/timeframe/date-range using
TradingView Bar Replay. Simulated executions are stored as
:class:`BacktestTrade` rows (kept separate from live ``trades`` so analytics never
mixes real and simulated P&L), and aggregate statistics are cached on the session
as JSONB for strategy comparison.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.domain.enums import TradeDirection
from xberg.shared.infrastructure import AuditMixin, Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum, trade_direction_enum

_PRICE = Numeric(20, 8)
_MONEY = Numeric(20, 4)


class BacktestStatus(StrEnum):
    """Lifecycle of a backtest session."""

    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


backtest_status_enum = pg_enum(BacktestStatus, "backtest_status")


class BacktestSession(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A named strategy backtest over a historical window."""

    __tablename__ = "backtest_sessions"
    __table_args__ = (
        Index("ix_backtest_sessions_user_id", "user_id"),
        Index("ix_backtest_sessions_strategy_id", "strategy_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    strategy_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("strategies.id", ondelete="SET NULL"), default=None
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    timeframe: Mapped[str | None] = mapped_column(String(16), default=None)
    start_date: Mapped[date | None] = mapped_column(default=None)
    end_date: Mapped[date | None] = mapped_column(default=None)
    starting_balance: Mapped[Decimal] = mapped_column(
        _MONEY, default=Decimal("10000"), server_default="10000", nullable=False
    )

    status: Mapped[BacktestStatus] = mapped_column(
        backtest_status_enum,
        default=BacktestStatus.ACTIVE,
        server_default=BacktestStatus.ACTIVE.value,
        nullable=False,
    )
    # Cached aggregate statistics (win rate, profit factor, expectancy, ...).
    results: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )

    trades: Mapped[list[BacktestTrade]] = relationship(
        back_populates="session", cascade="all, delete-orphan", passive_deletes=True
    )


class BacktestTrade(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A simulated trade executed within a backtest session."""

    __tablename__ = "backtest_trades"
    __table_args__ = (Index("ix_backtest_trades_session_id", "session_id"),)

    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("backtest_sessions.id", ondelete="CASCADE"), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    direction: Mapped[TradeDirection] = mapped_column(trade_direction_enum, nullable=False)

    entry_price: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    exit_price: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    entry_time: Mapped[datetime | None] = mapped_column(default=None)
    exit_time: Mapped[datetime | None] = mapped_column(default=None)
    position_size: Mapped[Decimal] = mapped_column(
        Numeric(20, 8), default=Decimal("0"), server_default="0", nullable=False
    )
    stop_loss: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    take_profit: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    pnl: Mapped[Decimal] = mapped_column(
        _MONEY, default=Decimal("0"), server_default="0", nullable=False
    )
    confluences_met: Mapped[list[Any]] = mapped_column(
        JSONB, default=list, server_default=text("'[]'::jsonb"), nullable=False
    )
    notes: Mapped[str | None] = mapped_column(String(2048), default=None)

    session: Mapped[BacktestSession] = relationship(back_populates="trades")


__all__ = [
    "BacktestSession",
    "BacktestStatus",
    "BacktestTrade",
    "backtest_status_enum",
]
