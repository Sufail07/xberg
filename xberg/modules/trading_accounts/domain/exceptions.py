"""Trading-accounts domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import ConflictError, NotFoundError, ValidationError


class TradingAccountNotFoundError(NotFoundError):
    """No trading account matches the id for this user."""

    code = "trading_account_not_found"


class AccountLimitReachedError(ConflictError):
    """The user's plan account quota is exhausted."""

    code = "account_limit_reached"


class CredentialsRequiredError(ValidationError):
    """A broker-sync account requires credentials that were not supplied."""

    code = "credentials_required"


class ManualAccountCredentialsError(ValidationError):
    """Credentials were supplied for a manual account, which cannot sync."""

    code = "manual_account_no_credentials"


__all__ = [
    "AccountLimitReachedError",
    "CredentialsRequiredError",
    "ManualAccountCredentialsError",
    "TradingAccountNotFoundError",
]
