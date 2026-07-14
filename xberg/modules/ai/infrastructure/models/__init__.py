"""AI insight model — generated pattern-detection and coaching insights.

The AI module analyses a user's trades and produces insights (e.g. "your win
rate drops 22% on trades held past 2h"). Each insight is persisted with a type,
confidence, human-readable summary and a structured JSONB payload backing the
finding, plus a dismiss flag so users can clear the feed.
"""

from __future__ import annotations

import uuid
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum


class InsightType(StrEnum):
    """Category of AI-generated insight."""

    PATTERN = "pattern"
    RISK = "risk"
    PSYCHOLOGY = "psychology"
    STRATEGY = "strategy"
    TIMING = "timing"


class InsightSeverity(StrEnum):
    """How strongly the insight should be surfaced."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


insight_type_enum = pg_enum(InsightType, "ai_insight_type")
insight_severity_enum = pg_enum(InsightSeverity, "ai_insight_severity")


class AIInsight(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A single AI-generated insight for a user."""

    __tablename__ = "ai_insights"
    __table_args__ = (
        Index("ix_ai_insights_user_id", "user_id"),
        Index("ix_ai_insights_type", "insight_type"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    insight_type: Mapped[InsightType] = mapped_column(insight_type_enum, nullable=False)
    severity: Mapped[InsightSeverity] = mapped_column(
        insight_severity_enum,
        default=InsightSeverity.INFO,
        server_default=InsightSeverity.INFO.value,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(String(4096), nullable=False)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), default=None)
    # Supporting evidence / metrics behind the insight.
    evidence: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )
    model: Mapped[str | None] = mapped_column(String(64), default=None)
    is_dismissed: Mapped[bool] = mapped_column(
        default=False, server_default=text("false"), nullable=False
    )


__all__ = [
    "AIInsight",
    "InsightSeverity",
    "InsightType",
    "insight_severity_enum",
    "insight_type_enum",
]
