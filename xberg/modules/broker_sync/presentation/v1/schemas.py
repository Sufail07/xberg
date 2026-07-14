"""Pydantic schemas for the broker-sync API."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConnectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    account_id: uuid.UUID
    platform: str
    health: str
    enabled: bool
    poll_interval_seconds: int
    consecutive_failures: int
    last_success_at: datetime | None
    last_failure_at: datetime | None


class SetEnabledRequest(BaseModel):
    enabled: bool


class SyncJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    connection_id: uuid.UUID
    status: str
    started_at: datetime | None
    finished_at: datetime | None
    trades_created: int
    trades_updated: int
    error: str | None
    created_at: datetime


class SyncTriggeredResponse(BaseModel):
    connection_id: uuid.UUID
    enqueued: bool
    task_id: str | None = None


__all__ = [
    "ConnectionResponse",
    "SetEnabledRequest",
    "SyncJobResponse",
    "SyncTriggeredResponse",
]
