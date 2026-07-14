"""Trades domain events (consumed by analytics/notifications via the future bus)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from xberg.shared.domain.enums import TradeSource


@dataclass(frozen=True, slots=True)
class TradeRecorded:
    """A trade was created (any source)."""

    trade_id: uuid.UUID
    user_id: uuid.UUID
    account_id: uuid.UUID
    source: TradeSource


@dataclass(frozen=True, slots=True)
class TradeUpdated:
    trade_id: uuid.UUID
    user_id: uuid.UUID


@dataclass(frozen=True, slots=True)
class TradeDeleted:
    trade_id: uuid.UUID
    user_id: uuid.UUID


@dataclass(frozen=True, slots=True)
class TradesBulkImported:
    """A batch of trades was imported for an account (invalidates analytics)."""

    user_id: uuid.UUID
    account_id: uuid.UUID
    count: int


__all__ = ["TradeDeleted", "TradeRecorded", "TradeUpdated", "TradesBulkImported"]
