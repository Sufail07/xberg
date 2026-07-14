"""Application-layer DTOs for the users context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class UpdateProfileCommand:
    """Fields a user may change on their own profile (None = leave unchanged)."""

    full_name: str | None = None
    avatar_url: str | None = None
    timezone: str | None = None


@dataclass(slots=True)
class ChangePasswordCommand:
    current_password: str
    new_password: str


@dataclass(slots=True)
class UserProfile:
    """Full profile projection returned to the owner."""

    id: uuid.UUID
    email: str
    full_name: str | None
    avatar_url: str | None
    timezone: str
    plan_tier: str
    is_verified: bool
    is_active: bool
    created_at: datetime
    roles: list[str]


@dataclass(slots=True)
class SessionInfo:
    """A user's active login session, for the sessions list."""

    id: uuid.UUID
    user_agent: str | None
    ip_address: str | None
    last_seen_at: datetime | None
    created_at: datetime
    expires_at: datetime
    current: bool = False


__all__ = [
    "ChangePasswordCommand",
    "SessionInfo",
    "UpdateProfileCommand",
    "UserProfile",
]
