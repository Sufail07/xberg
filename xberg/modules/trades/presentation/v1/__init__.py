"""Trades API router (v1).

Rich listing with filtering, sorting, pagination and search; full CRUD; and a
DB-side statistics endpoint. Reads require an active session; writes require the
``trades:write`` permission.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from xberg.core.pagination import Page, PageParams, SortParams, page_params
from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, require_permissions
from xberg.modules.trades.application.dto import (
    CreateTradeCommand,
    UpdateTradeCommand,
)
from xberg.modules.trades.domain.repositories import TradeFilter
from xberg.modules.trades.presentation.v1.dependencies import TradeServiceDep
from xberg.modules.trades.presentation.v1.schemas import (
    CreateTradeRequest,
    MessageResponse,
    TradeResponse,
    TradeStatsResponse,
    UpdateTradeRequest,
)
from xberg.modules.users.infrastructure.models import User
from xberg.shared.domain.enums import TradeDirection, TradeSource, TradeStatus

router = APIRouter()

WriteUser = Annotated[User, Depends(require_permissions("trades:write"))]

# Fields the client may sort by (mirrors the repository allowlist).
_SORTABLE = (
    "entry_time",
    "exit_time",
    "created_at",
    "pnl",
    "symbol",
    "position_size",
    "r_multiple",
)


def _build_filter(
    user_id: uuid.UUID,
    *,
    account_id: uuid.UUID | None,
    strategy_id: uuid.UUID | None,
    symbol: str | None,
    direction: TradeDirection | None,
    status_: TradeStatus | None,
    source: TradeSource | None,
    date_from: datetime | None,
    date_to: datetime | None,
    outcome: str | None,
    search: str | None,
    sort: str | None,
) -> TradeFilter:
    return TradeFilter(
        user_id=user_id,
        account_id=account_id,
        strategy_id=strategy_id,
        symbol=symbol,
        direction=direction,
        status=status_,
        source=source,
        date_from=date_from,
        date_to=date_to,
        outcome=outcome,
        search=search,
        sort=SortParams(sort, allowed=_SORTABLE, default="-entry_time").fields,
    )


@router.get("", response_model=Page[TradeResponse], summary="List trades (filter/sort/paginate)")
async def list_trades(
    user: ActiveUser,
    service: TradeServiceDep,
    page: Annotated[PageParams, Depends(page_params)],
    account_id: Annotated[uuid.UUID | None, Query()] = None,
    strategy_id: Annotated[uuid.UUID | None, Query()] = None,
    symbol: Annotated[str | None, Query()] = None,
    direction: Annotated[TradeDirection | None, Query()] = None,
    status_: Annotated[TradeStatus | None, Query(alias="status")] = None,
    source: Annotated[TradeSource | None, Query()] = None,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
    outcome: Annotated[str | None, Query(pattern="^(win|loss|breakeven)$")] = None,
    search: Annotated[str | None, Query()] = None,
    sort: Annotated[str | None, Query(description="e.g. -entry_time,symbol")] = None,
) -> Page[TradeResponse]:
    spec = _build_filter(
        user.id,
        account_id=account_id,
        strategy_id=strategy_id,
        symbol=symbol,
        direction=direction,
        status_=status_,
        source=source,
        date_from=date_from,
        date_to=date_to,
        outcome=outcome,
        search=search,
        sort=sort,
    )
    result = await service.list(spec, page)
    return Page[TradeResponse](
        items=[TradeResponse.model_validate(t) for t in result.items],
        meta=result.meta,
    )


@router.get("/stats", response_model=TradeStatsResponse, summary="Aggregate trade statistics")
async def trade_stats(
    user: ActiveUser,
    service: TradeServiceDep,
    account_id: Annotated[uuid.UUID | None, Query()] = None,
    strategy_id: Annotated[uuid.UUID | None, Query()] = None,
    symbol: Annotated[str | None, Query()] = None,
    direction: Annotated[TradeDirection | None, Query()] = None,
    source: Annotated[TradeSource | None, Query()] = None,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
) -> TradeStatsResponse:
    spec = _build_filter(
        user.id,
        account_id=account_id,
        strategy_id=strategy_id,
        symbol=symbol,
        direction=direction,
        status_=None,
        source=source,
        date_from=date_from,
        date_to=date_to,
        outcome=None,
        search=None,
        sort=None,
    )
    stats = await service.stats(spec)
    return TradeStatsResponse.model_validate(stats)


@router.post(
    "",
    response_model=TradeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a trade",
)
async def create_trade(
    body: CreateTradeRequest, user: WriteUser, service: TradeServiceDep
) -> TradeResponse:
    trade = await service.create(
        user.id,
        CreateTradeCommand(
            account_id=body.account_id,
            symbol=body.symbol,
            direction=body.direction,
            position_size=body.position_size,
            entry_price=body.entry_price,
            exit_price=body.exit_price,
            entry_time=body.entry_time,
            exit_time=body.exit_time,
            stop_loss=body.stop_loss,
            take_profit=body.take_profit,
            commission=body.commission,
            swap=body.swap,
            strategy_id=body.strategy_id,
            status=body.status,
            source=TradeSource.MANUAL,
            pnl_override=body.pnl_override,
        ),
    )
    return TradeResponse.model_validate(trade)


@router.get("/{trade_id}", response_model=TradeResponse, summary="Get one trade")
async def get_trade(
    trade_id: uuid.UUID, user: ActiveUser, service: TradeServiceDep
) -> TradeResponse:
    trade = await service.get(user.id, trade_id)
    return TradeResponse.model_validate(trade)


@router.patch("/{trade_id}", response_model=TradeResponse, summary="Update a trade")
async def update_trade(
    trade_id: uuid.UUID,
    body: UpdateTradeRequest,
    user: WriteUser,
    service: TradeServiceDep,
) -> TradeResponse:
    trade = await service.update(
        user.id,
        trade_id,
        UpdateTradeCommand(
            symbol=body.symbol,
            direction=body.direction,
            position_size=body.position_size,
            entry_price=body.entry_price,
            exit_price=body.exit_price,
            entry_time=body.entry_time,
            exit_time=body.exit_time,
            stop_loss=body.stop_loss,
            take_profit=body.take_profit,
            commission=body.commission,
            swap=body.swap,
            strategy_id=body.strategy_id,
            status=body.status,
        ),
    )
    return TradeResponse.model_validate(trade)


@router.delete("/{trade_id}", response_model=MessageResponse, summary="Delete a trade")
async def delete_trade(
    trade_id: uuid.UUID, user: WriteUser, service: TradeServiceDep
) -> MessageResponse:
    await service.delete(user.id, trade_id)
    return MessageResponse(message="Trade deleted.")


__all__ = ["router"]
