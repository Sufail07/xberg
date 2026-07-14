"""Broker sync models — connection health and per-run sync jobs.

A :class:`BrokerConnection` tracks the health of the link to a broker for a given
trading account (poll interval, consecutive failures, health state). Each polling
run is recorded as a :class:`SyncJob` for observability, retries and admin
broker-health dashboards.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.domain.enums import BrokerPlatform
from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import broker_platform_enum, pg_enum


class HealthState(StrEnum):
    """Rolling health classification of a broker connection."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    DOWN = "down"
    UNKNOWN = "unknown"


class SyncJobStatus(StrEnum):
    """Status of a single sync run."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


health_state_enum = pg_enum(HealthState, "broker_health_state")
sync_job_status_enum = pg_enum(SyncJobStatus, "sync_job_status")


class BrokerConnection(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Health and scheduling metadata for an account's broker link."""

    __tablename__ = "broker_connections"
    __table_args__ = (
        Index("ix_broker_connections_account_id", "account_id", unique=True),
        Index("ix_broker_connections_platform", "platform"),
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trading_accounts.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[BrokerPlatform] = mapped_column(broker_platform_enum, nullable=False)

    health: Mapped[HealthState] = mapped_column(
        health_state_enum,
        default=HealthState.UNKNOWN,
        server_default=HealthState.UNKNOWN.value,
        nullable=False,
    )
    poll_interval_seconds: Mapped[int] = mapped_column(
        Integer, default=900, server_default="900", nullable=False
    )
    consecutive_failures: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", nullable=False
    )
    enabled: Mapped[bool] = mapped_column(
        default=True, server_default=text("true"), nullable=False
    )
    last_success_at: Mapped[datetime | None] = mapped_column(default=None)
    last_failure_at: Mapped[datetime | None] = mapped_column(default=None)
    # Broker cursor/watermark for incremental sync (e.g. last trade timestamp/id).
    cursor: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )

    jobs: Mapped[list[SyncJob]] = relationship(
        back_populates="connection", cascade="all, delete-orphan", passive_deletes=True
    )


class SyncJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A single broker synchronisation run."""

    __tablename__ = "sync_jobs"
    __table_args__ = (
        Index("ix_sync_jobs_connection_id", "connection_id"),
        Index("ix_sync_jobs_status", "status"),
    )

    connection_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("broker_connections.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[SyncJobStatus] = mapped_column(
        sync_job_status_enum,
        default=SyncJobStatus.QUEUED,
        server_default=SyncJobStatus.QUEUED.value,
        nullable=False,
    )
    started_at: Mapped[datetime | None] = mapped_column(default=None)
    finished_at: Mapped[datetime | None] = mapped_column(default=None)
    trades_created: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    trades_updated: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    error: Mapped[str | None] = mapped_column(String(2048), default=None)

    connection: Mapped[BrokerConnection] = relationship(back_populates="jobs")


__all__ = [
    "BrokerConnection",
    "HealthState",
    "SyncJob",
    "SyncJobStatus",
    "health_state_enum",
    "sync_job_status_enum",
]
