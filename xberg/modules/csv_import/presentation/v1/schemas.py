"""Pydantic schemas for the CSV import API."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RowPreviewSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    row_number: int
    normalized: dict[str, Any]
    status: str
    error: str | None


class BatchPreviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    batch_id: uuid.UUID
    account_id: uuid.UUID
    filename: str
    status: str
    broker_template: str | None
    detected_headers: list[str]
    column_mapping: dict[str, str]
    total_rows: int
    valid_rows: int
    invalid_rows: int
    duplicate_rows: int
    sample: list[RowPreviewSchema]


class UpdateMappingRequest(BaseModel):
    # header -> canonical field
    column_mapping: dict[str, str] = Field(min_length=1)


class CommitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    batch_id: uuid.UUID
    imported: int
    duplicates: int
    skipped_invalid: int


class BatchSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    account_id: uuid.UUID
    filename: str
    status: str
    broker_template: str | None
    total_rows: int
    valid_rows: int
    duplicate_rows: int
    imported_rows: int
    created_at: datetime


class TemplateResponse(BaseModel):
    key: str
    label: str


__all__ = [
    "BatchPreviewResponse",
    "BatchSummaryResponse",
    "CommitResponse",
    "RowPreviewSchema",
    "TemplateResponse",
    "UpdateMappingRequest",
]
