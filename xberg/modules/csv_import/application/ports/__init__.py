"""Application ports for the CSV import context."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(slots=True)
class ImportedTradeRow:
    """A normalized, validated trade row ready to hand to the trades module."""

    normalized: dict[str, Any]


@dataclass(slots=True)
class ImportOutcome:
    created: int
    duplicates: int
    created_ids: list[uuid.UUID]


class TradeImporter(Protocol):
    """Bridges the import context to the trades module's bulk-create use case.

    Kept as a port so the CSV context does not depend on the trades application
    service directly — the adapter in infrastructure wires them together.
    """

    async def import_rows(
        self,
        user_id: uuid.UUID,
        account_id: uuid.UUID,
        rows: list[ImportedTradeRow],
    ) -> ImportOutcome: ...


__all__ = ["ImportOutcome", "ImportedTradeRow", "TradeImporter"]
