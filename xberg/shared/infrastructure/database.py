"""SQLAlchemy declarative base and reusable ORM mixins.

Every ORM model in Xberg inherits from :class:`Base`, which supplies:

* A deterministic **naming convention** for constraints/indexes so Alembic
  autogenerate produces stable, human-readable migration names.
* A **type annotation map** giving sensible Postgres column types for common
  Python types (UUID, ``datetime`` with timezone, ``str`` → TEXT, ``dict`` →
  JSONB, ``Decimal`` → NUMERIC).

Cross-cutting concerns are provided as mixins:

* :class:`UUIDPrimaryKeyMixin` — UUID v4 primary keys (no ID enumeration).
* :class:`TimestampMixin` — ``created_at`` / ``updated_at`` audit fields.
* :class:`SoftDeleteMixin` — ``deleted_at`` tombstone for soft deletes.
* :class:`AuditMixin` = timestamps + soft delete, the default for aggregates.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import Numeric

# Stable naming convention → predictable constraint/index names in migrations.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata_obj = MetaData(naming_convention=NAMING_CONVENTION)


class Base(DeclarativeBase):
    """Declarative base shared by all Xberg ORM models."""

    metadata = metadata_obj

    # Map Python annotations to Postgres-appropriate column types.
    type_annotation_map = {
        uuid.UUID: PGUUID(as_uuid=True),
        datetime: DateTime(timezone=True),
        dict[str, Any]: JSONB,
        list[Any]: JSONB,
        Decimal: Numeric(20, 8),
    }

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        pk = getattr(self, "id", None)
        return f"<{self.__class__.__name__} id={pk}>"


class UUIDPrimaryKeyMixin:
    """Adds a UUID v4 primary key column named ``id``."""

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
        sort_order=-100,
    )


class TimestampMixin:
    """Adds ``created_at`` and ``updated_at`` audit timestamps (UTC)."""

    created_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        server_default=func.now(),
        nullable=False,
        sort_order=100,
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        sort_order=101,
    )


class SoftDeleteMixin:
    """Adds a nullable ``deleted_at`` tombstone for soft deletion.

    A ``NULL`` value means the row is live. Repositories filter on
    ``deleted_at IS NULL`` by default; hard deletes remain possible for
    GDPR erasure.
    """

    deleted_at: Mapped[datetime | None] = mapped_column(
        default=None,
        nullable=True,
        index=True,
        sort_order=102,
    )

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

    def soft_delete(self) -> None:
        """Mark the row as deleted (idempotent)."""
        if self.deleted_at is None:
            self.deleted_at = datetime.now(UTC)

    def restore(self) -> None:
        """Clear the soft-delete tombstone."""
        self.deleted_at = None


class AuditMixin(TimestampMixin, SoftDeleteMixin):
    """Timestamps + soft delete — the default mixin for aggregate roots."""


__all__ = [
    "AuditMixin",
    "Base",
    "SoftDeleteMixin",
    "TimestampMixin",
    "UUIDPrimaryKeyMixin",
    "metadata_obj",
]
