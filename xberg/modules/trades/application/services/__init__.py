"""TradeService — create/import/query/update trades with enrichment.

Enforces account ownership, applies P&L / R-multiple enrichment via
:class:`TradeEnrichmentService`, deduplicates imported trades by broker id, and
exposes filtered/paginated listing plus DB-side aggregate statistics.
"""

from __future__ import annotations

import uuid
from decimal import Decimal

from xberg.core.pagination import Page, PageParams
from xberg.modules.trades.application.dto import (
    BulkImportResult,
    CreateTradeCommand,
    TradeStats,
    TradeView,
    UpdateTradeCommand,
)
from xberg.modules.trades.domain.events import (
    TradeDeleted,
    TradeRecorded,
    TradesBulkImported,
    TradeUpdated,
)
from xberg.modules.trades.domain.exceptions import (
    InvalidTradeError,
    TradeNotFoundError,
)
from xberg.modules.trades.domain.repositories import (
    TradeAggregates,
    TradeFilter,
    TradeRepository,
)
from xberg.modules.trades.domain.services import (
    EnrichmentInput,
    TradeEnrichmentService,
)
from xberg.modules.trades.infrastructure.models import Trade
from xberg.modules.trading_accounts.domain.exceptions import (
    TradingAccountNotFoundError,
)


class TradeService:
    """Application service for the trades context."""

    def __init__(self, *, trades: TradeRepository) -> None:
        self._trades = trades

    # -- writes --------------------------------------------------------------
    async def create(self, user_id: uuid.UUID, cmd: CreateTradeCommand) -> TradeView:
        if not await self._trades.account_belongs_to_user(user_id, cmd.account_id):
            raise TradingAccountNotFoundError()
        self._validate(cmd)
        trade = self._build(user_id, cmd)
        await self._trades.add(trade)
        await self._trades.flush()
        _ = TradeRecorded(
            trade_id=trade.id,
            user_id=user_id,
            account_id=trade.account_id,
            source=trade.source,
        )
        return self._view(trade)

    async def bulk_create(
        self, user_id: uuid.UUID, account_id: uuid.UUID, commands: list[CreateTradeCommand]
    ) -> BulkImportResult:
        """Insert many trades for one account, skipping broker-id duplicates.

        Used by CSV import and broker sync. Deduplicates both against existing
        rows and within the batch itself.
        """
        if not await self._trades.account_belongs_to_user(user_id, account_id):
            raise TradingAccountNotFoundError()

        created_ids: list[uuid.UUID] = []
        duplicates = 0
        seen_external: set[str] = set()

        for cmd in commands:
            cmd.account_id = account_id
            ext = cmd.external_trade_id
            if ext:
                if ext in seen_external:
                    duplicates += 1
                    continue
                if await self._trades.get_by_external_id(account_id, ext) is not None:
                    duplicates += 1
                    continue
                seen_external.add(ext)
            self._validate(cmd)
            trade = self._build(user_id, cmd)
            await self._trades.add(trade)
            await self._trades.flush()
            created_ids.append(trade.id)

        _ = TradesBulkImported(user_id=user_id, account_id=account_id, count=len(created_ids))
        return BulkImportResult(
            created=len(created_ids), duplicates=duplicates, created_ids=created_ids
        )

    async def update(
        self, user_id: uuid.UUID, trade_id: uuid.UUID, cmd: UpdateTradeCommand
    ) -> TradeView:
        trade = await self._require(user_id, trade_id)
        for attr in (
            "symbol",
            "direction",
            "position_size",
            "entry_price",
            "exit_price",
            "entry_time",
            "exit_time",
            "stop_loss",
            "take_profit",
            "commission",
            "swap",
            "strategy_id",
            "status",
        ):
            value = getattr(cmd, attr)
            if value is not None:
                setattr(trade, attr, value)

        if trade.entry_time and trade.exit_time and trade.exit_time < trade.entry_time:
            raise InvalidTradeError("Exit time cannot precede entry time.")

        # Recompute derived metrics after any change.
        result = TradeEnrichmentService.enrich(self._enrichment_input(trade))
        trade.pnl = result.net_pnl
        trade.r_multiple = result.r_multiple
        await self._trades.flush()
        _ = TradeUpdated(trade_id=trade.id, user_id=user_id)
        return self._view(trade)

    async def delete(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> None:
        trade = await self._require(user_id, trade_id)
        trade.soft_delete()
        await self._trades.flush()
        _ = TradeDeleted(trade_id=trade.id, user_id=user_id)

    # -- reads ---------------------------------------------------------------
    async def get(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> TradeView:
        return self._view(await self._require(user_id, trade_id))

    async def list(self, spec: TradeFilter, page: PageParams) -> Page[TradeView]:
        trades, total = await self._trades.list(spec, page)
        return Page.create([self._view(t) for t in trades], total=total, params=page)

    async def stats(self, spec: TradeFilter) -> TradeStats:
        agg = await self._trades.aggregates(spec)
        return self._to_stats(agg)

    # -- helpers -------------------------------------------------------------
    def _build(self, user_id: uuid.UUID, cmd: CreateTradeCommand) -> Trade:
        result = TradeEnrichmentService.enrich(
            EnrichmentInput(
                direction=cmd.direction,
                entry_price=cmd.entry_price,
                exit_price=cmd.exit_price,
                position_size=cmd.position_size,
                stop_loss=cmd.stop_loss,
                commission=cmd.commission,
                swap=cmd.swap,
            )
        )
        pnl = cmd.pnl_override if cmd.pnl_override is not None else result.net_pnl
        return Trade(
            account_id=cmd.account_id,
            user_id=user_id,
            strategy_id=cmd.strategy_id,
            symbol=cmd.symbol.strip().upper(),
            direction=cmd.direction,
            status=cmd.status,
            source=cmd.source,
            entry_price=cmd.entry_price,
            exit_price=cmd.exit_price,
            entry_time=cmd.entry_time,
            exit_time=cmd.exit_time,
            position_size=cmd.position_size,
            stop_loss=cmd.stop_loss,
            take_profit=cmd.take_profit,
            pnl=pnl,
            commission=cmd.commission,
            swap=cmd.swap,
            r_multiple=result.r_multiple,
            external_trade_id=cmd.external_trade_id,
        )

    @staticmethod
    def _enrichment_input(trade: Trade) -> EnrichmentInput:
        return EnrichmentInput(
            direction=trade.direction,
            entry_price=trade.entry_price,
            exit_price=trade.exit_price,
            position_size=trade.position_size,
            stop_loss=trade.stop_loss,
            commission=trade.commission,
            swap=trade.swap,
        )

    @staticmethod
    def _validate(cmd: CreateTradeCommand) -> None:
        if cmd.position_size < 0:
            raise InvalidTradeError("Position size cannot be negative.")
        if (
            cmd.entry_time is not None
            and cmd.exit_time is not None
            and cmd.exit_time < cmd.entry_time
        ):
            raise InvalidTradeError("Exit time cannot precede entry time.")

    async def _require(self, user_id: uuid.UUID, trade_id: uuid.UUID) -> Trade:
        trade = await self._trades.get(user_id, trade_id)
        if trade is None:
            raise TradeNotFoundError()
        return trade

    @staticmethod
    def _to_stats(agg: TradeAggregates) -> TradeStats:
        win_rate = (agg.wins / agg.total * 100) if agg.total else 0.0
        profit_factor: float | None
        if agg.gross_loss != 0:
            profit_factor = agg.gross_profit / abs(agg.gross_loss)
        else:
            profit_factor = None  # undefined without any losses
        expectancy = (agg.net_pnl / agg.total) if agg.total else 0.0
        return TradeStats(
            total=agg.total,
            wins=agg.wins,
            losses=agg.losses,
            breakeven=agg.breakeven,
            win_rate=round(win_rate, 2),
            net_pnl=round(agg.net_pnl, 2),
            gross_profit=round(agg.gross_profit, 2),
            gross_loss=round(agg.gross_loss, 2),
            profit_factor=round(profit_factor, 2) if profit_factor is not None else None,
            expectancy=round(expectancy, 2),
            avg_win=round(agg.avg_win, 2),
            avg_loss=round(agg.avg_loss, 2),
            largest_win=round(agg.largest_win, 2),
            largest_loss=round(agg.largest_loss, 2),
            total_commission=round(agg.total_commission, 2),
        )

    @staticmethod
    def _view(trade: Trade) -> TradeView:
        return TradeView(
            id=trade.id,
            account_id=trade.account_id,
            strategy_id=trade.strategy_id,
            symbol=trade.symbol,
            direction=trade.direction,
            status=trade.status,
            source=trade.source,
            entry_price=trade.entry_price,
            exit_price=trade.exit_price,
            entry_time=trade.entry_time,
            exit_time=trade.exit_time,
            position_size=trade.position_size,
            stop_loss=trade.stop_loss,
            take_profit=trade.take_profit,
            pnl=trade.pnl,
            commission=trade.commission,
            swap=trade.swap,
            r_multiple=trade.r_multiple,
            external_trade_id=trade.external_trade_id,
            hold_duration_seconds=trade.hold_duration_seconds,
            created_at=trade.created_at,
        )


__all__ = ["TradeService"]
