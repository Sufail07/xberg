"""Pydantic schemas for the journal API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ConfluenceMetSchema(BaseModel):
    key: str
    met: bool


class UpsertJournalRequest(BaseModel):
    notes: str | None = Field(default=None, max_length=8192)
    emotion: str | None = Field(default=None, max_length=50)
    market_condition: str | None = Field(default=None, max_length=50)
    rating: int | None = Field(default=None, ge=1, le=5)
    confluences_met: list[dict[str, Any]] | None = None
    tradingview_url: str | None = Field(default=None, max_length=1024)
    screenshot_keys: list[str] | None = Field(default=None, max_length=20)


class ScreenshotSchema(BaseModel):
    key: str
    url: str


class JournalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trade_id: uuid.UUID
    notes: str | None
    emotion: str | None
    market_condition: str | None
    rating: int | None
    confluences_met: list[dict[str, Any]]
    tradingview_url: str | None
    screenshots: list[ScreenshotSchema]
    created_at: datetime | None
    updated_at: datetime | None


class ScreenshotUploadRequestSchema(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content_type: str | None = Field(default=None, max_length=100)


class ScreenshotUploadResponse(BaseModel):
    key: str
    upload_url: str
    expires_in: int


class CreateTagRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str | None = Field(default=None, max_length=50)
    color: str = Field(default="#3b82f6", pattern=r"^#[0-9a-fA-F]{6}$")


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    category: str | None
    color: str


class SetTradeTagsRequest(BaseModel):
    tag_ids: list[uuid.UUID] = Field(default_factory=list, max_length=50)


class MessageResponse(BaseModel):
    message: str


__all__ = [
    "CreateTagRequest",
    "JournalResponse",
    "MessageResponse",
    "ScreenshotUploadRequestSchema",
    "ScreenshotUploadResponse",
    "SetTradeTagsRequest",
    "TagResponse",
    "UpsertJournalRequest",
]
