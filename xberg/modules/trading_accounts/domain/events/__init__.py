"""Trading-accounts domain events (for the forthcoming core/events bus)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from xberg.shared.domain.enums import BrokerPlatform


@dataclass(frozen=True, slots=True)
class TradingAccountCreated:
    account_id: uuid.UUID
    user_id: uuid.UUID
    platform: BrokerPlatform


@dataclass(frozen=True, slots=True)
class TradingAccountCredentialsUpdated:
    account_id: uuid.UUID
    user_id: uuid.UUID


@dataclass(frozen=True, slots=True)
class TradingAccountDeleted:
    account_id: uuid.UUID
    user_id: uuid.UUID


__all__ = [
    "TradingAccountCreated",
    "TradingAccountCredentialsUpdated",
    "TradingAccountDeleted",
]
