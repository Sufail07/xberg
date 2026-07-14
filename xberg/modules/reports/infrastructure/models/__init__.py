"""Reports model — generated exportable reports (PDF/CSV).

Report generation is asynchronous (Celery): a request creates a
:class:`GeneratedReport` row in ``pending`` state; a worker renders the artefact,
uploads it to object storage, and flips the row to ``ready`` with a storage key
and expiry. The ``parameters`` JSONB captures the filters used (date range,
accounts, strategies).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum


class ReportFormat(StrEnum):
    """Output format of a generated report."""

    PDF = "pdf"
    CSV = "csv"
    XLSX = "xlsx"


class ReportStatus(StrEnum):
    """Lifecycle of a report generation request."""

    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    FAILED = "failed"
    EXPIRED = "expired"


report_format_enum = pg_enum(ReportFormat, "report_format")
report_status_enum = pg_enum(ReportStatus, "report_status")


class GeneratedReport(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An exportable report artefact requested by a user."""

    __tablename__ = "generated_reports"
    __table_args__ = (Index("ix_generated_reports_user_id", "user_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    report_type: Mapped[str] = mapped_column(String(64), nullable=False)
    format: Mapped[ReportFormat] = mapped_column(
        report_format_enum,
        default=ReportFormat.PDF,
        server_default=ReportFormat.PDF.value,
        nullable=False,
    )
    status: Mapped[ReportStatus] = mapped_column(
        report_status_enum,
        default=ReportStatus.PENDING,
        server_default=ReportStatus.PENDING.value,
        nullable=False,
    )
    parameters: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )
    storage_key: Mapped[str | None] = mapped_column(String(1024), default=None)
    error: Mapped[str | None] = mapped_column(String(2048), default=None)
    generated_at: Mapped[datetime | None] = mapped_column(default=None)
    expires_at: Mapped[datetime | None] = mapped_column(default=None)


__all__ = [
    "GeneratedReport",
    "ReportFormat",
    "ReportStatus",
    "report_format_enum",
    "report_status_enum",
]
