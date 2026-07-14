"""User aggregate — the identity root of the platform.

A user owns trading accounts, trades, strategies, journals, communities and a
subscription. Authentication artefacts (sessions, tokens, OAuth links, roles)
live in the ``auth`` module and reference this table.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.domain.enums import PlanTier
from xberg.shared.infrastructure import AuditMixin, Base, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import plan_tier_enum

if TYPE_CHECKING:
    from xberg.modules.auth.infrastructure.models import (
        OAuthAccount,
        Role,
        UserSession,
    )
    from xberg.modules.settings.infrastructure.models import UserSettings


class User(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A registered platform user."""

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_email_lower", text("lower(email)"), unique=True),
        Index("ix_users_plan_tier", "plan_tier"),
    )

    email: Mapped[str] = mapped_column(String(320), nullable=False)
    # Nullable: OAuth-only users have no local password.
    password_hash: Mapped[str | None] = mapped_column(String(255), default=None)
    full_name: Mapped[str | None] = mapped_column(String(255), default=None)
    avatar_url: Mapped[str | None] = mapped_column(String(1024), default=None)

    plan_tier: Mapped[PlanTier] = mapped_column(
        plan_tier_enum,
        default=PlanTier.FREE,
        server_default=PlanTier.FREE.value,
        nullable=False,
    )
    timezone: Mapped[str] = mapped_column(String(64), default="UTC", server_default="UTC")

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=text("true"), nullable=False
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text("false"), nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text("false"), nullable=False
    )
    email_verified_at: Mapped[datetime | None] = mapped_column(default=None)
    last_login_at: Mapped[datetime | None] = mapped_column(default=None)

    # --- Relationships (intra-identity context) ---
    roles: Mapped[list[Role]] = relationship(
        secondary="user_roles",
        back_populates="users",
        lazy="selectin",
    )
    sessions: Mapped[list[UserSession]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    oauth_accounts: Mapped[list[OAuthAccount]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    user_settings: Mapped[UserSettings | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )

    @property
    def has_password(self) -> bool:
        return self.password_hash is not None

    def has_role(self, slug: str) -> bool:
        return any(role.slug == slug for role in self.roles)


__all__ = ["User"]
