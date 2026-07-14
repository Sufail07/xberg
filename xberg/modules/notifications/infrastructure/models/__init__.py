"""Notification model — in-app and delivered user notifications.

A unified notification record covering system events (sync completed, import
finished, subscription changes, community invites). Delivery channel and read
state are tracked; a JSONB ``data`` payload carries context for deep-linking in
the UI.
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


class NotificationChannel(StrEnum):
    """How a notification is delivered."""

    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"


class NotificationCategory(StrEnum):
    """Broad category used for grouping and user preferences."""

    SYSTEM = "system"
    SYNC = "sync"
    IMPORT = "import"
    BILLING = "billing"
    COMMUNITY = "community"
    INSIGHT = "insight"


notification_channel_enum = pg_enum(NotificationChannel, "notification_channel")
notification_category_enum = pg_enum(NotificationCategory, "notification_category")


class Notification(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A single notification addressed to a user."""

    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_user_id", "user_id"),
        # Fast unread-count query per user.
        Index("ix_notifications_user_read", "user_id", "read_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    category: Mapped[NotificationCategory] = mapped_column(
        notification_category_enum,
        default=NotificationCategory.SYSTEM,
        server_default=NotificationCategory.SYSTEM.value,
        nullable=False,
    )
    channel: Mapped[NotificationChannel] = mapped_column(
        notification_channel_enum,
        default=NotificationChannel.IN_APP,
        server_default=NotificationChannel.IN_APP.value,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str | None] = mapped_column(String(2048), default=None)
    data: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )
    read_at: Mapped[datetime | None] = mapped_column(default=None)
    delivered_at: Mapped[datetime | None] = mapped_column(default=None)

    @property
    def is_read(self) -> bool:
        return self.read_at is not None


__all__ = [
    "Notification",
    "NotificationCategory",
    "NotificationChannel",
    "notification_category_enum",
    "notification_channel_enum",
]
