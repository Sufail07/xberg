"""UserService — self-service profile, password and session use-cases.

Depends only on the users repository/session-manager ports and a password
hasher, so it is fully unit-testable with fakes. Persistence commits at the
request boundary (the ``get_session`` dependency).
"""

from __future__ import annotations

import uuid

from xberg.modules.auth.domain.value_objects import Password
from xberg.modules.users.application.dto import (
    ChangePasswordCommand,
    SessionInfo,
    UpdateProfileCommand,
    UserProfile,
)
from xberg.modules.users.application.ports import PasswordHasher
from xberg.modules.users.domain.events import (
    UserDeactivated,
    UserPasswordChanged,
    UserProfileUpdated,
)
from xberg.modules.users.domain.exceptions import (
    IncorrectPasswordError,
    PasswordUnavailableError,
    UserNotFoundError,
)
from xberg.modules.users.domain.repositories import SessionManager, UserRepository
from xberg.modules.users.infrastructure.models import User


class UserService:
    """Application service for user self-management."""

    def __init__(
        self,
        *,
        users: UserRepository,
        sessions: SessionManager,
        hasher: PasswordHasher,
    ) -> None:
        self._users = users
        self._sessions = sessions
        self._hasher = hasher

    async def get_profile(self, user_id: uuid.UUID) -> UserProfile:
        user = await self._require_user(user_id)
        return self._project(user)

    async def update_profile(
        self, user_id: uuid.UUID, cmd: UpdateProfileCommand
    ) -> UserProfile:
        """Apply non-None profile fields and return the updated profile."""
        user = await self._require_user(user_id)

        changed: list[str] = []
        if cmd.full_name is not None and cmd.full_name != user.full_name:
            user.full_name = cmd.full_name.strip() or None
            changed.append("full_name")
        if cmd.avatar_url is not None and cmd.avatar_url != user.avatar_url:
            user.avatar_url = cmd.avatar_url.strip() or None
            changed.append("avatar_url")
        if cmd.timezone is not None and cmd.timezone != user.timezone:
            user.timezone = cmd.timezone.strip()
            changed.append("timezone")

        await self._users.flush()
        _ = UserProfileUpdated(user_id=user.id, changed_fields=tuple(changed))
        return self._project(user)

    async def change_password(
        self, user_id: uuid.UUID, cmd: ChangePasswordCommand, *, current_session_id: uuid.UUID
    ) -> None:
        """Change the password, then revoke every other session for safety."""
        user = await self._require_user(user_id)
        if not user.has_password:
            raise PasswordUnavailableError()
        if not self._hasher.verify(cmd.current_password, user.password_hash or ""):
            raise IncorrectPasswordError()

        Password(cmd.new_password)  # enforce strength policy
        user.password_hash = self._hasher.hash(cmd.new_password)
        await self._users.flush()
        await self._sessions.revoke_others(user_id, keep_session_id=current_session_id)
        _ = UserPasswordChanged(user_id=user_id)

    async def deactivate_account(self, user_id: uuid.UUID) -> None:
        """Soft-delete the account and revoke all sessions."""
        user = await self._require_user(user_id)
        user.is_active = False
        user.soft_delete()
        await self._users.flush()
        await self._sessions.revoke_all(user_id)
        _ = UserDeactivated(user_id=user_id)

    async def list_sessions(
        self, user_id: uuid.UUID, *, current_session_id: uuid.UUID | None = None
    ) -> list[SessionInfo]:
        active = await self._sessions.list_active(user_id)
        return [
            SessionInfo(
                id=s.id,
                user_agent=s.user_agent,
                ip_address=s.ip_address,
                last_seen_at=s.last_seen_at,
                created_at=s.created_at,
                expires_at=s.expires_at,
                current=s.id == current_session_id,
            )
            for s in active
        ]

    async def revoke_session(self, user_id: uuid.UUID, session_id: uuid.UUID) -> None:
        found = await self._sessions.revoke_one(user_id, session_id)
        if not found:
            raise UserNotFoundError("Session not found.")

    # -- helpers -------------------------------------------------------------
    async def _require_user(self, user_id: uuid.UUID) -> User:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return user

    @staticmethod
    def _project(user: User) -> UserProfile:
        return UserProfile(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            timezone=user.timezone,
            plan_tier=user.plan_tier.value,
            is_verified=user.is_verified,
            is_active=user.is_active,
            created_at=user.created_at,
            roles=[role.slug for role in user.roles],
        )


__all__ = ["UserService"]
