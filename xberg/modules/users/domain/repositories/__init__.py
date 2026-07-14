"""Repository ports for the users context.

``UserRepository`` covers profile persistence of the :class:`User` aggregate.
``SessionManager`` abstracts login-session listing/revocation so the users
context can manage sessions (change-password, deactivate) without depending on
auth's concrete repositories — the composition root supplies an implementation
that operates over the shared session ORM models.
"""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from xberg.modules.users.infrastructure.models import User


@dataclass(slots=True)
class ActiveSession:
    """A read model of a user's active login session."""

    id: uuid.UUID
    user_agent: str | None
    ip_address: str | None
    last_seen_at: datetime | None
    created_at: datetime
    expires_at: datetime


class UserRepository(ABC):
    """Persistence operations for the user profile."""

    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> User | None: ...

    @abstractmethod
    async def flush(self) -> None:
        """Flush pending changes within the request's unit of work."""


class SessionManager(ABC):
    """Login-session listing and revocation."""

    @abstractmethod
    async def list_active(self, user_id: uuid.UUID) -> list[ActiveSession]: ...

    @abstractmethod
    async def revoke_one(self, user_id: uuid.UUID, session_id: uuid.UUID) -> bool:
        """Revoke a single session owned by the user. Returns True if found."""

    @abstractmethod
    async def revoke_all(self, user_id: uuid.UUID) -> None:
        """Revoke every active session for the user."""

    @abstractmethod
    async def revoke_others(self, user_id: uuid.UUID, keep_session_id: uuid.UUID) -> None:
        """Revoke all of the user's sessions except the one to keep."""


__all__ = ["ActiveSession", "SessionManager", "UserRepository"]
