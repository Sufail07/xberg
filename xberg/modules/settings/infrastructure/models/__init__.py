"""User settings/preferences model.

Holds per-user preferences that are large or numerous enough to warrant their
own row rather than living on ``users`` (notification toggles, display
preferences, default account/currency, arbitrary JSON blob for forward-compat).
One-to-one with :class:`~xberg.modules.users.infrastructure.models.User`.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.infrastructure import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from xberg.modules.users.infrastructure.models import User


class UserSettings(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Preferences and feature toggles for a single user."""

    __tablename__ = "user_settings"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    # Display
    theme: Mapped[str] = mapped_column(String(16), default="dark", server_default="dark")
    default_currency: Mapped[str] = mapped_column(
        String(3), default="USD", server_default="USD"
    )
    default_account_id: Mapped[uuid.UUID | None] = mapped_column(default=None)
    date_format: Mapped[str] = mapped_column(
        String(32), default="YYYY-MM-DD", server_default="YYYY-MM-DD"
    )

    # Notification channels
    email_notifications: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=text("true")
    )
    push_notifications: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text("false")
    )
    weekly_report_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=text("true")
    )

    # Forward-compatible free-form preferences.
    preferences: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="user_settings")


__all__ = ["UserSettings"]
