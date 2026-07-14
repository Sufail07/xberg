"""Application ports for the broker-sync context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Protocol

from xberg.modules.broker_sync.domain.services import BrokerTrade


@dataclass(slots=True)
class SyncImportOutcome:
    created: int
    duplicates: int


class SyncTradeImporter(Protocol):
    """Persists broker-fetched trades via the trades module (dedup + enrich)."""

    async def import_broker_trades(
        self,
        user_id: uuid.UUID,
        account_id: uuid.UUID,
        trades: list[BrokerTrade],
    ) -> SyncImportOutcome: ...


__all__ = ["SyncImportOutcome", "SyncTradeImporter"]
