"""Community models — communities, memberships and invitations.

Supports the "Share Mode" mentorship feature: a user creates a community, invites
friends/mentors/students by email or shareable token, and members join with a
role governing what they can see/do. Membership is a first-class row (not a bare
join table) so it can carry a role and join timestamp.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.infrastructure import AuditMixin, Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum


class CommunityVisibility(StrEnum):
    """Who can discover/join a community."""

    PRIVATE = "private"
    UNLISTED = "unlisted"
    PUBLIC = "public"


class CommunityRole(StrEnum):
    """A member's role within a community."""

    OWNER = "owner"
    ADMIN = "admin"
    MENTOR = "mentor"
    MEMBER = "member"
    VIEWER = "viewer"


class InviteStatus(StrEnum):
    """State of a community invitation."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    EXPIRED = "expired"
    REVOKED = "revoked"


community_visibility_enum = pg_enum(CommunityVisibility, "community_visibility")
community_role_enum = pg_enum(CommunityRole, "community_role")
invite_status_enum = pg_enum(InviteStatus, "community_invite_status")


class Community(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A shared space owned by a user for mentors/students."""

    __tablename__ = "communities"
    __table_args__ = (Index("ix_communities_owner_id", "owner_id"),)

    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2048), default=None)
    visibility: Mapped[CommunityVisibility] = mapped_column(
        community_visibility_enum,
        default=CommunityVisibility.PRIVATE,
        server_default=CommunityVisibility.PRIVATE.value,
        nullable=False,
    )

    members: Mapped[list[CommunityMember]] = relationship(
        back_populates="community", cascade="all, delete-orphan", passive_deletes=True
    )
    invites: Mapped[list[CommunityInvite]] = relationship(
        back_populates="community", cascade="all, delete-orphan", passive_deletes=True
    )


class CommunityMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A user's membership of a community with a role."""

    __tablename__ = "community_members"
    __table_args__ = (
        UniqueConstraint("community_id", "user_id", name="community_member_unique"),
        Index("ix_community_members_user_id", "user_id"),
    )

    community_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("communities.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[CommunityRole] = mapped_column(
        community_role_enum,
        default=CommunityRole.MEMBER,
        server_default=CommunityRole.MEMBER.value,
        nullable=False,
    )
    joined_at: Mapped[datetime] = mapped_column(
        default=None, server_default=text("now()"), nullable=False
    )

    community: Mapped[Community] = relationship(back_populates="members")


class CommunityInvite(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An invitation to join a community by email or shareable token."""

    __tablename__ = "community_invites"
    __table_args__ = (Index("ix_community_invites_community_id", "community_id"),)

    community_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("communities.id", ondelete="CASCADE"), nullable=False
    )
    email: Mapped[str | None] = mapped_column(String(320), default=None)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    role: Mapped[CommunityRole] = mapped_column(
        community_role_enum,
        default=CommunityRole.MEMBER,
        server_default=CommunityRole.MEMBER.value,
        nullable=False,
    )
    status: Mapped[InviteStatus] = mapped_column(
        invite_status_enum,
        default=InviteStatus.PENDING,
        server_default=InviteStatus.PENDING.value,
        nullable=False,
    )
    invited_by_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), default=None
    )
    expires_at: Mapped[datetime | None] = mapped_column(default=None)
    accepted_at: Mapped[datetime | None] = mapped_column(default=None)

    community: Mapped[Community] = relationship(back_populates="invites")


__all__ = [
    "Community",
    "CommunityInvite",
    "CommunityMember",
    "CommunityRole",
    "CommunityVisibility",
    "InviteStatus",
    "community_role_enum",
    "community_visibility_enum",
    "invite_status_enum",
]
