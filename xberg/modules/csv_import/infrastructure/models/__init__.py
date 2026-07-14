"""CSV import models — batches and staged rows.

A CSV upload creates an :class:`ImportBatch` capturing the source file, the
detected broker template, the resolved column mapping (JSONB) and a running
status. Each parsed line becomes an :class:`ImportRow` in a staging area so the
whole import can be previewed, validated and rolled back atomically before
committing to ``trades``.
"""

from __future__ import annotations

import uuid
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum


class ImportStatus(StrEnum):
    """Lifecycle of a CSV import batch."""

    UPLOADED = "uploaded"
    MAPPING = "mapping"
    PREVIEW = "preview"
    VALIDATING = "validating"
    COMMITTED = "committed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class ImportRowStatus(StrEnum):
    """Per-row outcome within a batch."""

    PENDING = "pending"
    VALID = "valid"
    INVALID = "invalid"
    DUPLICATE = "duplicate"
    IMPORTED = "imported"


import_status_enum = pg_enum(ImportStatus, "import_status")
import_row_status_enum = pg_enum(ImportRowStatus, "import_row_status")


class ImportBatch(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A single CSV import job for a trading account."""

    __tablename__ = "import_batches"
    __table_args__ = (Index("ix_import_batches_user_id", "user_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trading_accounts.id", ondelete="CASCADE"), nullable=False
    )

    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    storage_key: Mapped[str | None] = mapped_column(String(1024), default=None)
    broker_template: Mapped[str | None] = mapped_column(String(64), default=None)

    status: Mapped[ImportStatus] = mapped_column(
        import_status_enum,
        default=ImportStatus.UPLOADED,
        server_default=ImportStatus.UPLOADED.value,
        nullable=False,
    )
    # Resolved header→field mapping, e.g. {"Symbol": "symbol", "Profit": "pnl"}.
    column_mapping: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )

    total_rows: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    valid_rows: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    duplicate_rows: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    imported_rows: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    error: Mapped[str | None] = mapped_column(String(2048), default=None)

    rows: Mapped[list[ImportRow]] = relationship(
        back_populates="batch", cascade="all, delete-orphan", passive_deletes=True
    )


class ImportRow(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A staged CSV row awaiting validation/commit."""

    __tablename__ = "import_rows"
    __table_args__ = (Index("ix_import_rows_batch_id", "batch_id"),)

    batch_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("import_batches.id", ondelete="CASCADE"), nullable=False
    )
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)

    # Raw parsed cells and the normalised trade payload after mapping.
    raw: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )
    normalized: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )

    status: Mapped[ImportRowStatus] = mapped_column(
        import_row_status_enum,
        default=ImportRowStatus.PENDING,
        server_default=ImportRowStatus.PENDING.value,
        nullable=False,
    )
    error: Mapped[str | None] = mapped_column(String(1024), default=None)
    # Set once the row is committed to the trades table.
    trade_id: Mapped[uuid.UUID | None] = mapped_column(default=None)

    batch: Mapped[ImportBatch] = relationship(back_populates="rows")


__all__ = [
    "ImportBatch",
    "ImportRow",
    "ImportRowStatus",
    "ImportStatus",
    "import_row_status_enum",
    "import_status_enum",
]
