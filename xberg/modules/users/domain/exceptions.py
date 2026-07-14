"""Users domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import AuthenticationError, NotFoundError


class UserNotFoundError(NotFoundError):
    """No user matches the given identifier."""

    code = "user_not_found"


class IncorrectPasswordError(AuthenticationError):
    """The supplied current password is incorrect."""

    code = "incorrect_password"


class PasswordUnavailableError(AuthenticationError):
    """The account has no local password (OAuth-only) and cannot change it."""

    code = "password_unavailable"


__all__ = [
    "IncorrectPasswordError",
    "PasswordUnavailableError",
    "UserNotFoundError",
]
