"""Adapter bridging broker-fetched trades to the trades module."""

from __future__ import annotations

import uuid

from xberg.modules.broker_sync.application.ports import (
    SyncImportOutcome,
    SyncTradeImporter,
)
from xberg.modules.broker_sync.domain.services import BrokerTrade
from xberg.modules.trades.application.dto import CreateTradeCommand
from xberg.modules.trades.application.services import TradeService
from xberg.shared.domain.enums import TradeSource, TradeStatus


class TradeServiceSyncImporter(SyncTradeImporter):
    """Persists broker trades via ``TradeService.bulk_create`` (dedup + enrich)."""

    def __init__(self, trades: TradeService) -> None:
        self._trades = trades

    async def import_broker_trades(
        self,
        user_id: uuid.UUID,
        account_id: uuid.UUID,
        trades: list[BrokerTrade],
    ) -> SyncImportOutcome:
        commands = [self._to_command(account_id, t) for t in trades]
        result = await self._trades.bulk_create(user_id, account_id, commands)
        return SyncImportOutcome(created=result.created, duplicates=result.duplicates)

    @staticmethod
    def _to_command(account_id: uuid.UUID, t: BrokerTrade) -> CreateTradeCommand:
        return CreateTradeCommand(
            account_id=account_id,
            symbol=t.symbol,
            direction=t.direction,
            position_size=t.position_size,
            entry_price=t.entry_price,
            exit_price=t.exit_price,
            entry_time=t.entry_time,
            exit_time=t.exit_time,
            stop_loss=t.stop_loss,
            take_profit=t.take_profit,
            commission=t.commission,
            swap=t.swap,
            status=TradeStatus.CLOSED,
            source=TradeSource.AUTO_SYNC,
            external_trade_id=t.external_trade_id,
            pnl_override=t.pnl,  # trust broker-reported P&L when present
        )


__all__ = ["TradeServiceSyncImporter"]
