"""Calendar model — economic calendar / high-impact news events.

The calendar view overlays high-impact macro events onto daily P&L cells so
traders can correlate results with news. Events are ingested from an external
economic-calendar source and stored globally (not per-user); the impact level is
a simple ordinal string.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from sqlalchemy import Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum


class EventImpact(StrEnum):
    """Expected market impact of an economic event."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


event_impact_enum = pg_enum(EventImpact, "event_impact")


class EconomicEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A scheduled macroeconomic release (e.g. NFP, CPI, rate decision)."""

    __tablename__ = "economic_events"
    __table_args__ = (
        UniqueConstraint("source", "external_id", name="economic_event_source_ref"),
        Index("ix_economic_events_scheduled_at", "scheduled_at"),
        Index("ix_economic_events_currency", "currency"),
    )

    source: Mapped[str] = mapped_column(String(64), nullable=False)
    external_id: Mapped[str | None] = mapped_column(String(128), default=None)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    country: Mapped[str | None] = mapped_column(String(64), default=None)
    currency: Mapped[str | None] = mapped_column(String(8), default=None)
    impact: Mapped[EventImpact] = mapped_column(
        event_impact_enum,
        default=EventImpact.LOW,
        server_default=EventImpact.LOW.value,
        nullable=False,
    )
    scheduled_at: Mapped[datetime] = mapped_column(nullable=False)
    actual: Mapped[str | None] = mapped_column(String(64), default=None)
    forecast: Mapped[str | None] = mapped_column(String(64), default=None)
    previous: Mapped[str | None] = mapped_column(String(64), default=None)


__all__ = ["EconomicEvent", "EventImpact", "event_impact_enum"]
