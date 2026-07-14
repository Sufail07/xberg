"""Trade model — the central transactional record of the platform.

All trades are uniform regardless of source (manual, CSV import, auto-sync,
backtest) so analytics can treat them identically. Monetary and price columns use
``Numeric`` for exactness. ``external_trade_id`` + ``account_id`` are uniquely
constrained to make re-imports idempotent (duplicate detection).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.domain.enums import TradeDirection, TradeSource, TradeStatus
from xberg.shared.infrastructure import AuditMixin, Base, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import (
    trade_direction_enum,
    trade_source_enum,
    trade_status_enum,
)

# Price precision (8 dp) suits FX/crypto; money precision (2-4 dp) suits P&L.
_PRICE = Numeric(20, 8)
_MONEY = Numeric(20, 4)
_SIZE = Numeric(20, 8)


class Trade(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A single trade (round-trip position) recorded against an account."""

    __tablename__ = "trades"
    __table_args__ = (
        UniqueConstraint("account_id", "external_trade_id", name="account_external_trade"),
        Index("ix_trades_user_id", "user_id"),
        Index("ix_trades_account_id", "account_id"),
        Index("ix_trades_strategy_id", "strategy_id"),
        Index("ix_trades_symbol", "symbol"),
        # Hot path: a user's trades ordered by entry time (dashboards, calendar).
        Index("ix_trades_user_entry_time", "user_id", "entry_time"),
        CheckConstraint("position_size >= 0", name="position_size_non_negative"),
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trading_accounts.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    strategy_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("strategies.id", ondelete="SET NULL"), default=None
    )

    symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    direction: Mapped[TradeDirection] = mapped_column(trade_direction_enum, nullable=False)
    status: Mapped[TradeStatus] = mapped_column(
        trade_status_enum,
        default=TradeStatus.CLOSED,
        server_default=TradeStatus.CLOSED.value,
        nullable=False,
    )
    source: Mapped[TradeSource] = mapped_column(
        trade_source_enum,
        default=TradeSource.MANUAL,
        server_default=TradeSource.MANUAL.value,
        nullable=False,
    )

    # Execution
    entry_price: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    exit_price: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    entry_time: Mapped[datetime | None] = mapped_column(default=None)
    exit_time: Mapped[datetime | None] = mapped_column(default=None)
    position_size: Mapped[Decimal] = mapped_column(
        _SIZE, default=Decimal("0"), server_default=text("0"), nullable=False
    )

    # Risk management
    stop_loss: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)
    take_profit: Mapped[Decimal | None] = mapped_column(_PRICE, default=None)

    # Results (net P&L stored; gross derivable via commission).
    pnl: Mapped[Decimal] = mapped_column(
        _MONEY, default=Decimal("0"), server_default=text("0"), nullable=False
    )
    commission: Mapped[Decimal] = mapped_column(
        _MONEY, default=Decimal("0"), server_default=text("0"), nullable=False
    )
    swap: Mapped[Decimal] = mapped_column(
        _MONEY, default=Decimal("0"), server_default=text("0"), nullable=False
    )
    # Realised risk multiple (pnl / initial risk); computed on enrichment.
    r_multiple: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), default=None)

    # Broker-native id used for idempotent re-import / dedup.
    external_trade_id: Mapped[str | None] = mapped_column(String(128), default=None)

    @property
    def is_win(self) -> bool:
        return self.pnl > 0

    @property
    def hold_duration_seconds(self) -> float | None:
        if self.entry_time and self.exit_time:
            return (self.exit_time - self.entry_time).total_seconds()
        return None


__all__ = ["Trade"]
