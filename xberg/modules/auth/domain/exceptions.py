"""Auth domain exceptions (framework-agnostic).

These extend the shared error hierarchy so the presentation layer maps them to
HTTP responses automatically, while the domain/application layers stay free of
FastAPI imports.
"""

from __future__ import annotations

from xberg.core.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)


class EmailAlreadyRegisteredError(ConflictError):
    """An account already exists for this email."""

    code = "email_already_registered"


class InvalidCredentialsError(AuthenticationError):
    """Email/password combination is invalid."""

    code = "invalid_credentials"


class AccountInactiveError(AuthenticationError):
    """The account is disabled."""

    code = "account_inactive"


class EmailNotVerifiedError(AuthenticationError):
    """The account's email has not been verified."""

    code = "email_not_verified"


class InvalidTokenError(AuthenticationError):
    """A verification/reset/refresh token is invalid, expired or already used."""

    code = "invalid_token"


class UserNotFoundError(NotFoundError):
    """No user matches the given identifier."""

    code = "user_not_found"


class WeakPasswordError(ValidationError):
    """The supplied password does not meet strength requirements."""

    code = "weak_password"


class OAuthError(AuthenticationError):
    """An OAuth flow failed."""

    code = "oauth_error"


__all__ = [
    "AccountInactiveError",
    "EmailAlreadyRegisteredError",
    "EmailNotVerifiedError",
    "InvalidCredentialsError",
    "InvalidTokenError",
    "OAuthError",
    "UserNotFoundError",
    "WeakPasswordError",
]
