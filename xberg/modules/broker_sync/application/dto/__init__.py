"""Application-layer DTOs for the broker-sync context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class ConnectionView:
    id: uuid.UUID
    account_id: uuid.UUID
    platform: str
    health: str
    enabled: bool
    poll_interval_seconds: int
    consecutive_failures: int
    last_success_at: datetime | None
    last_failure_at: datetime | None


@dataclass(slots=True)
class SyncJobView:
    id: uuid.UUID
    connection_id: uuid.UUID
    status: str
    started_at: datetime | None
    finished_at: datetime | None
    trades_created: int
    trades_updated: int
    error: str | None
    created_at: datetime


@dataclass(slots=True)
class SyncResult:
    connection_id: uuid.UUID
    status: str
    trades_created: int
    duplicates: int
    error: str | None = None


__all__ = ["ConnectionView", "SyncJobView", "SyncResult"]
