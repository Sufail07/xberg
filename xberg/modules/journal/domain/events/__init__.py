"""Journal domain events."""

from __future__ import annotations

import uuid
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class JournalEntryUpserted:
    entry_id: uuid.UUID
    trade_id: uuid.UUID
    user_id: uuid.UUID


@dataclass(frozen=True, slots=True)
class TradeTagsChanged:
    trade_id: uuid.UUID
    user_id: uuid.UUID
    tag_count: int


__all__ = ["JournalEntryUpserted", "TradeTagsChanged"]
