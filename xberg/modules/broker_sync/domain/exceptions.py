"""Broker sync domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import ConflictError, NotFoundError, ValidationError, XbergError


class BrokerConnectionNotFoundError(NotFoundError):
    """No broker connection matches the id/account for this user."""

    code = "broker_connection_not_found"


class BrokerUnavailableError(XbergError):
    """The broker API could not be reached or authenticated."""

    status_code = 502
    code = "broker_unavailable"


class UnsupportedBrokerError(ValidationError):
    """No sync adapter is registered for the platform."""

    code = "unsupported_broker"


class SyncInProgressError(ConflictError):
    """A sync is already running for this connection."""

    code = "sync_in_progress"


class MissingCredentialsError(ValidationError):
    """The account has no stored credentials to sync with."""

    code = "missing_broker_credentials"


__all__ = [
    "BrokerConnectionNotFoundError",
    "BrokerUnavailableError",
    "MissingCredentialsError",
    "SyncInProgressError",
    "UnsupportedBrokerError",
]
