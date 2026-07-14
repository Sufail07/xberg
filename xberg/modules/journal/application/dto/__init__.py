"""Application-layer DTOs for the journal context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class ConfluenceMet:
    key: str
    met: bool


@dataclass(slots=True)
class UpsertJournalCommand:
    """Create-or-update payload for a trade's journal (None = leave unchanged)."""

    notes: str | None = None
    emotion: str | None = None
    market_condition: str | None = None
    rating: int | None = None
    confluences_met: list[dict[str, Any]] | None = None
    tradingview_url: str | None = None
    # Object keys already uploaded via presigned URLs (client confirms upload).
    screenshot_keys: list[str] | None = None


@dataclass(slots=True)
class ScreenshotView:
    key: str
    url: str  # presigned GET URL


@dataclass(slots=True)
class JournalView:
    id: uuid.UUID
    trade_id: uuid.UUID
    notes: str | None
    emotion: str | None
    market_condition: str | None
    rating: int | None
    confluences_met: list[dict[str, Any]]
    tradingview_url: str | None
    screenshots: list[ScreenshotView] = field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass(slots=True)
class ScreenshotUploadRequest:
    filename: str
    content_type: str | None = None


@dataclass(slots=True)
class ScreenshotUploadTarget:
    key: str
    upload_url: str
    expires_in: int


@dataclass(slots=True)
class TagView:
    id: uuid.UUID
    name: str
    category: str | None
    color: str


@dataclass(slots=True)
class CreateTagCommand:
    name: str
    category: str | None = None
    color: str = "#3b82f6"


__all__ = [
    "ConfluenceMet",
    "CreateTagCommand",
    "JournalView",
    "ScreenshotUploadRequest",
    "ScreenshotUploadTarget",
    "ScreenshotView",
    "TagView",
    "UpsertJournalCommand",
]
