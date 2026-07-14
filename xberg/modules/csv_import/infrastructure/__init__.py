"""Infrastructure adapters for the CSV import context."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from xberg.modules.csv_import.application.ports import (
    ImportOutcome,
    ImportedTradeRow,
    TradeImporter,
)
from xberg.modules.trades.application.dto import CreateTradeCommand
from xberg.modules.trades.application.services import TradeService
from xberg.shared.domain.enums import TradeDirection, TradeSource, TradeStatus


class TradeServiceImporter(TradeImporter):
    """Bridges normalized import rows to ``TradeService.bulk_create``.

    Converts each normalized dict (Decimals/datetimes stored as ISO strings) into
    a :class:`CreateTradeCommand` tagged as a CSV-import trade, then delegates to
    the trades module which enriches P&L and dedupes against existing trades.
    """

    def __init__(self, trades: TradeService) -> None:
        self._trades = trades

    async def import_rows(
        self,
        user_id: uuid.UUID,
        account_id: uuid.UUID,
        rows: list[ImportedTradeRow],
    ) -> ImportOutcome:
        commands = [self._to_command(account_id, r.normalized) for r in rows]
        result = await self._trades.bulk_create(user_id, account_id, commands)
        return ImportOutcome(
            created=result.created,
            duplicates=result.duplicates,
            created_ids=result.created_ids,
        )

    @staticmethod
    def _to_command(account_id: uuid.UUID, norm: dict[str, Any]) -> CreateTradeCommand:
        return CreateTradeCommand(
            account_id=account_id,
            symbol=str(norm["symbol"]),
            direction=TradeDirection(norm["direction"]),
            position_size=_dec(norm.get("position_size")) or Decimal("0"),
            entry_price=_dec(norm.get("entry_price")),
            exit_price=_dec(norm.get("exit_price")),
            entry_time=_dt(norm.get("entry_time")),
            exit_time=_dt(norm.get("exit_time")),
            stop_loss=_dec(norm.get("stop_loss")),
            take_profit=_dec(norm.get("take_profit")),
            commission=_dec(norm.get("commission")) or Decimal("0"),
            swap=_dec(norm.get("swap")) or Decimal("0"),
            status=TradeStatus.CLOSED,
            source=TradeSource.CSV_IMPORT,
            external_trade_id=norm.get("external_trade_id"),
            # If the broker file reported P&L, trust it over the computed value.
            pnl_override=_dec(norm.get("pnl")),
        )


def _dec(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    return Decimal(str(value))


def _dt(value: Any) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value)


__all__ = ["TradeServiceImporter"]
