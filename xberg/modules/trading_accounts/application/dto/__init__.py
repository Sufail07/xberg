"""Application-layer DTOs for the trading-accounts context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from xberg.shared.domain.enums import (
    AccountType,
    BrokerPlatform,
    Currency,
    SyncStatus,
)


@dataclass(slots=True)
class CreateAccountCommand:
    name: str
    platform: BrokerPlatform
    account_type: AccountType = AccountType.LIVE
    currency: Currency = Currency.USD
    initial_balance: Decimal = Decimal("0")
    server: str | None = None
    external_account_id: str | None = None
    # Plaintext broker credentials; encrypted before persistence, never returned.
    credentials: dict[str, str] | None = None


@dataclass(slots=True)
class UpdateAccountCommand:
    """Editable profile fields (None = leave unchanged)."""

    name: str | None = None
    account_type: AccountType | None = None
    currency: Currency | None = None
    initial_balance: Decimal | None = None
    current_balance: Decimal | None = None
    server: str | None = None


@dataclass(slots=True)
class AccountView:
    """Safe projection of an account — credentials are NEVER included."""

    id: uuid.UUID
    name: str
    platform: BrokerPlatform
    account_type: AccountType
    currency: Currency
    initial_balance: Decimal
    current_balance: Decimal
    server: str | None
    external_account_id: str | None
    sync_status: SyncStatus
    last_sync_at: datetime | None
    last_sync_error: str | None
    has_credentials: bool
    created_at: datetime


@dataclass(slots=True)
class CurrencyTotal:
    currency: str
    initial_balance: Decimal
    current_balance: Decimal
    pnl: Decimal


@dataclass(slots=True)
class PortfolioSummary:
    """Aggregated portfolio view across a user's accounts.

    Totals are grouped by currency (summing across currencies would be
    meaningless without FX conversion, which is out of scope here).
    """

    account_count: int
    accounts: list[AccountView] = field(default_factory=list)
    totals_by_currency: list[CurrencyTotal] = field(default_factory=list)


__all__ = [
    "AccountView",
    "CreateAccountCommand",
    "CurrencyTotal",
    "PortfolioSummary",
    "UpdateAccountCommand",
]
