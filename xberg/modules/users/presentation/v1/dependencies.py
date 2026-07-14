"""FastAPI dependency wiring for the users context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.modules.auth.infrastructure.adapters import Argon2PasswordHasher
from xberg.modules.users.application.services import UserService
from xberg.modules.users.infrastructure.repositories import (
    SqlAlchemySessionManager,
    SqlAlchemyUserRepository,
)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_user_service(session: SessionDep) -> UserService:
    """Construct the UserService wired to this request's session."""
    return UserService(
        users=SqlAlchemyUserRepository(session),
        sessions=SqlAlchemySessionManager(session),
        hasher=Argon2PasswordHasher(),
    )


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


__all__ = ["UserServiceDep", "get_user_service"]
