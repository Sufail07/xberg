"""Pydantic schemas for the trading-accounts API.

Note the asymmetry: ``credentials`` is **write-only** (accepted on create/update)
and never appears in any response — responses expose only ``has_credentials``.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from xberg.shared.domain.enums import (
    AccountType,
    BrokerPlatform,
    Currency,
    SyncStatus,
)


class CreateAccountRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    platform: BrokerPlatform
    account_type: AccountType = AccountType.LIVE
    currency: Currency = Currency.USD
    initial_balance: Decimal = Field(default=Decimal("0"), ge=0)
    server: str | None = Field(default=None, max_length=128)
    external_account_id: str | None = Field(default=None, max_length=128)
    credentials: dict[str, str] | None = None


class UpdateAccountRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    account_type: AccountType | None = None
    currency: Currency | None = None
    initial_balance: Decimal | None = Field(default=None, ge=0)
    current_balance: Decimal | None = Field(default=None)
    server: str | None = Field(default=None, max_length=128)


class UpdateCredentialsRequest(BaseModel):
    credentials: dict[str, str] = Field(min_length=1)


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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


class CurrencyTotalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    initial_balance: Decimal
    current_balance: Decimal
    pnl: Decimal


class PortfolioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_count: int
    accounts: list[AccountResponse]
    totals_by_currency: list[CurrencyTotalResponse]


class MessageResponse(BaseModel):
    message: str


__all__ = [
    "AccountResponse",
    "CreateAccountRequest",
    "CurrencyTotalResponse",
    "MessageResponse",
    "PortfolioResponse",
    "UpdateAccountRequest",
    "UpdateCredentialsRequest",
]
