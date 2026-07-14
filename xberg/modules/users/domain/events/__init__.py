"""Users domain events.

Plain immutable value objects describing things that happened to a user. They
are defined here for the forthcoming ``core/events`` bus (later step); the users
service constructs them so downstream contexts (analytics, notifications) can
subscribe without the users module knowing about them.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserProfileUpdated:
    """A user's profile fields changed."""

    user_id: uuid.UUID
    changed_fields: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class UserPasswordChanged:
    """A user changed their password (other sessions revoked)."""

    user_id: uuid.UUID


@dataclass(frozen=True, slots=True)
class UserDeactivated:
    """A user deactivated (soft-deleted) their account."""

    user_id: uuid.UUID


__all__ = ["UserDeactivated", "UserPasswordChanged", "UserProfileUpdated"]
