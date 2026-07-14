"""Strategy model with a structured confluence checklist.

A strategy is more than a tag: it carries a list of named confluences (entry
criteria) stored as JSONB, e.g. ``[{"key": "fvg", "name": "Fair Value Gap"}]``.
Trades reference their strategy and record which confluences were met (in the
journal), enabling per-confluence win-rate analytics.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import AuditMixin, Base, UUIDPrimaryKeyMixin


class Strategy(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A user-defined trading strategy and its confluence definitions."""

    __tablename__ = "strategies"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="user_strategy_name"),
        Index("ix_strategies_user_id", "user_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2048), default=None)
    color: Mapped[str] = mapped_column(String(7), default="#3b82f6", server_default="#3b82f6")

    # Confluence definitions: list of {"key": str, "name": str}.
    confluences: Mapped[list[Any]] = mapped_column(
        JSONB, default=list, server_default=text("'[]'::jsonb"), nullable=False
    )
    is_archived: Mapped[bool] = mapped_column(
        default=False, server_default=text("false"), nullable=False
    )


__all__ = ["Strategy"]
