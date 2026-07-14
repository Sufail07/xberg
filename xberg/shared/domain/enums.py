"""Shared domain enumerations used across multiple bounded contexts.

Keeping these in the shared kernel avoids duplication and guarantees that, e.g.,
the subscription context and the users context agree on the set of plan tiers.
Each is a ``str`` enum so it serialises cleanly and stores as a native Postgres
value.
"""

from __future__ import annotations

from enum import StrEnum


class PlanTier(StrEnum):
    """Subscription plan tiers (freemium model)."""

    FREE = "free"
    BASIC = "basic"
    PRO = "pro"


class Currency(StrEnum):
    """Supported account currencies (ISO 4217 subset)."""

    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    AUD = "AUD"
    CAD = "CAD"
    CHF = "CHF"


class TradeDirection(StrEnum):
    """Direction of a position."""

    LONG = "long"
    SHORT = "short"


class TradeStatus(StrEnum):
    """Lifecycle status of a trade record."""

    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class TradeSource(StrEnum):
    """How a trade entered the system."""

    MANUAL = "manual"
    CSV_IMPORT = "csv_import"
    AUTO_SYNC = "auto_sync"
    BACKTEST = "backtest"


class BrokerPlatform(StrEnum):
    """Broker / trading platform a trading account belongs to."""

    MANUAL = "manual"
    MT5 = "mt5"
    CTRADER = "ctrader"
    TRADELOCKER = "tradelocker"
    TRADOVATE = "tradovate"
    NINJATRADER = "ninjatrader"
    # Roadmap platforms (reserved so enum values stay stable):
    IBKR = "ibkr"
    BINANCE = "binance"
    BYBIT = "bybit"


class AccountType(StrEnum):
    """Whether a trading account is demo or live capital."""

    DEMO = "demo"
    LIVE = "live"


class SyncStatus(StrEnum):
    """State of a trading account's synchronisation."""

    PENDING = "pending"
    SYNCING = "syncing"
    ACTIVE = "active"
    ERROR = "error"
    DISABLED = "disabled"


__all__ = [
    "AccountType",
    "BrokerPlatform",
    "Currency",
    "PlanTier",
    "SyncStatus",
    "TradeDirection",
    "TradeSource",
    "TradeStatus",
]
