"""Journal, tag and trade-tag models.

The journal captures the qualitative side of a trade: notes, emotion, screenshots
(S3/MinIO object keys), a TradingView chart URL, and which of the strategy's
confluences were actually met. Tags provide flexible cross-cutting categorisation
via a many-to-many join with trades.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import AuditMixin, Base, TimestampMixin, UUIDPrimaryKeyMixin


class JournalEntry(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """Rich qualitative journal attached to a trade (one per trade)."""

    __tablename__ = "journal_entries"
    __table_args__ = (
        UniqueConstraint("trade_id", name="journal_trade_unique"),
        Index("ix_journal_entries_user_id", "user_id"),
    )

    trade_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trades.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    notes: Mapped[str | None] = mapped_column(String(8192), default=None)
    emotion: Mapped[str | None] = mapped_column(String(50), default=None)
    market_condition: Mapped[str | None] = mapped_column(String(50), default=None)
    rating: Mapped[int | None] = mapped_column(default=None)  # 1-5 execution quality

    # Confluences actually met on this trade: list of {"key": str, "met": bool}.
    confluences_met: Mapped[list[Any]] = mapped_column(
        JSONB, default=list, server_default=text("'[]'::jsonb"), nullable=False
    )
    # Object-storage keys for uploaded chart screenshots.
    screenshots: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list, server_default=text("'{}'::varchar[]"), nullable=False
    )
    tradingview_url: Mapped[str | None] = mapped_column(String(1024), default=None)


class Tag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A reusable, user-scoped label for trades (setup, mistake, session, etc.)."""

    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="user_tag_name"),
        Index("ix_tags_user_id", "user_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str | None] = mapped_column(String(50), default=None)
    color: Mapped[str] = mapped_column(String(7), default="#3b82f6", server_default="#3b82f6")


class TradeTag(TimestampMixin, Base):
    """Association between a trade and a tag (composite primary key)."""

    __tablename__ = "trade_tags"

    trade_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trades.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    )


__all__ = ["JournalEntry", "Tag", "TradeTag"]
