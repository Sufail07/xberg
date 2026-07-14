"""Application-layer DTOs for the CSV import context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class UploadCommand:
    account_id: uuid.UUID
    filename: str
    content: str  # decoded CSV text
    broker_template: str | None = None


@dataclass(slots=True)
class RowPreview:
    row_number: int
    normalized: dict[str, Any]
    status: str
    error: str | None = None


@dataclass(slots=True)
class BatchPreview:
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
    sample: list[RowPreview] = field(default_factory=list)


@dataclass(slots=True)
class CommitResult:
    batch_id: uuid.UUID
    imported: int
    duplicates: int
    skipped_invalid: int


@dataclass(slots=True)
class BatchSummary:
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


__all__ = [
    "BatchPreview",
    "BatchSummary",
    "CommitResult",
    "RowPreview",
    "UploadCommand",
]
