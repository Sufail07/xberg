"""Analytics snapshot model — pre-computed metrics for fast dashboards.

Rather than recomputing win rate / profit factor / drawdown on every dashboard
load (expensive for users with thousands of trades), the analytics engine
persists aggregated results here keyed by ``(user, account, metric_type,
period)``. The metric payload is JSONB so new metrics need no schema change.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin


class AnalyticsSnapshot(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A cached aggregate metric over a period for a user (optionally per account)."""

    __tablename__ = "analytics_snapshots"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "account_id",
            "metric_type",
            "period_start",
            "period_end",
            name="analytics_snapshot_scope",
        ),
        Index("ix_analytics_snapshots_user_id", "user_id"),
        Index("ix_analytics_snapshots_metric", "metric_type"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    # Null account_id => portfolio-wide aggregate across all accounts.
    account_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("trading_accounts.id", ondelete="CASCADE"), default=None
    )

    metric_type: Mapped[str] = mapped_column(String(64), nullable=False)
    period_start: Mapped[date | None] = mapped_column(default=None)
    period_end: Mapped[date | None] = mapped_column(default=None)

    data: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )


__all__ = ["AnalyticsSnapshot"]
