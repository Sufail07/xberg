"""Application-wide exception types and FastAPI exception handlers.

Domain and application layers raise these framework-agnostic errors; the
presentation layer maps them to HTTP responses via :func:`register_exception_handlers`.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from xberg.core.logging import get_logger

logger = get_logger("xberg.exceptions")


class XbergError(Exception):
    """Base class for all application errors.

    :param message: Human-readable error message.
    :param code: Stable machine-readable error code (e.g. ``user_not_found``).
    :param status_code: HTTP status to surface at the API boundary.
    :param details: Optional structured context for the client.
    """

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "internal_error"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.__class__.__doc__ or "An error occurred."
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(XbergError):
    """Requested resource does not exist."""

    status_code = status.HTTP_404_NOT_FOUND
    code = "not_found"


class ConflictError(XbergError):
    """Resource conflicts with existing state (e.g. duplicate)."""

    status_code = status.HTTP_409_CONFLICT
    code = "conflict"


class ValidationError(XbergError):
    """Input failed a business/domain validation rule."""

    status_code = 422  # Unprocessable Content
    code = "validation_error"


class AuthenticationError(XbergError):
    """Caller is not authenticated."""

    status_code = status.HTTP_401_UNAUTHORIZED
    code = "unauthenticated"


class PermissionDeniedError(XbergError):
    """Caller is authenticated but not authorised."""

    status_code = status.HTTP_403_FORBIDDEN
    code = "permission_denied"


class RateLimitError(XbergError):
    """Caller exceeded an allowed request rate."""

    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    code = "rate_limited"


def _error_body(code: str, message: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details or {}}}


def register_exception_handlers(app: FastAPI) -> None:
    """Attach JSON error handlers to the FastAPI application."""

    @app.exception_handler(XbergError)
    async def _handle_xberg_error(_: Request, exc: XbergError) -> JSONResponse:
        if exc.status_code >= 500:
            logger.error("application_error", code=exc.code, message=exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code, exc.message, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_body(
                "request_validation_error",
                "Request validation failed.",
                {"errors": jsonable_encoder(exc.errors())},
            ),
        )


__all__ = [
    "AuthenticationError",
    "ConflictError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "ValidationError",
    "XbergError",
    "register_exception_handlers",
]
