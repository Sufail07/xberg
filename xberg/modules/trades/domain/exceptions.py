"""Trades domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import ConflictError, NotFoundError, ValidationError


class TradeNotFoundError(NotFoundError):
    """No trade matches the id for this user."""

    code = "trade_not_found"


class InvalidTradeError(ValidationError):
    """The trade violates a domain invariant (e.g. exit before entry)."""

    code = "invalid_trade"


class DuplicateTradeError(ConflictError):
    """A trade with the same external id already exists on the account."""

    code = "duplicate_trade"


__all__ = ["DuplicateTradeError", "InvalidTradeError", "TradeNotFoundError"]
