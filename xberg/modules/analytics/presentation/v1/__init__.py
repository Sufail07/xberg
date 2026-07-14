"""Analytics API router (v1).

Read-only dashboard endpoints: overview KPIs, equity curve, drawdown, P&L
calendar, day/hour heatmap, and per-strategy / per-instrument breakdowns. Every
endpoint shares the same scope filter (account, strategy, date range) provided as
a dependency. All require an active session.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from xberg.modules.analytics.application.dto import AnalyticsFilter
from xberg.modules.analytics.presentation.v1.dependencies import AnalyticsServiceDep
from xberg.modules.analytics.presentation.v1.schemas import (
    BreakdownRowResponse,
    CalendarDayResponse,
    EquityCurveResponse,
    HeatCellResponse,
    OverviewResponse,
)
from xberg.modules.auth.presentation.v1.dependencies import ActiveUser

router = APIRouter()


def analytics_filter(
    user: ActiveUser,
    account_id: Annotated[uuid.UUID | None, Query()] = None,
    strategy_id: Annotated[uuid.UUID | None, Query()] = None,
    date_from: Annotated[datetime | None, Query()] = None,
    date_to: Annotated[datetime | None, Query()] = None,
) -> AnalyticsFilter:
    """Shared scope filter for all analytics endpoints."""
    return AnalyticsFilter(
        user_id=user.id,
        account_id=account_id,
        strategy_id=strategy_id,
        date_from=date_from,
        date_to=date_to,
    )


FilterDep = Annotated[AnalyticsFilter, Depends(analytics_filter)]


@router.get("/overview", response_model=OverviewResponse, summary="Headline KPIs")
async def overview(spec: FilterDep, service: AnalyticsServiceDep) -> OverviewResponse:
    return OverviewResponse.model_validate(await service.overview(spec))


@router.get("/equity-curve", response_model=EquityCurveResponse, summary="Equity curve")
async def equity_curve(spec: FilterDep, service: AnalyticsServiceDep) -> EquityCurveResponse:
    return EquityCurveResponse.model_validate(await service.equity_curve(spec))


@router.get(
    "/calendar",
    response_model=list[CalendarDayResponse],
    summary="Daily P&L calendar",
)
async def calendar(spec: FilterDep, service: AnalyticsServiceDep) -> list[CalendarDayResponse]:
    return [CalendarDayResponse.model_validate(d) for d in await service.calendar(spec)]


@router.get(
    "/heatmap",
    response_model=list[HeatCellResponse],
    summary="Day-of-week × hour performance heatmap",
)
async def heatmap(spec: FilterDep, service: AnalyticsServiceDep) -> list[HeatCellResponse]:
    return [HeatCellResponse.model_validate(c) for c in await service.heatmap(spec)]


@router.get(
    "/by-strategy",
    response_model=list[BreakdownRowResponse],
    summary="Performance by strategy",
)
async def by_strategy(
    spec: FilterDep, service: AnalyticsServiceDep
) -> list[BreakdownRowResponse]:
    return [BreakdownRowResponse.model_validate(r) for r in await service.by_strategy(spec)]


@router.get(
    "/by-instrument",
    response_model=list[BreakdownRowResponse],
    summary="Performance by instrument",
)
async def by_instrument(
    spec: FilterDep, service: AnalyticsServiceDep
) -> list[BreakdownRowResponse]:
    return [BreakdownRowResponse.model_validate(r) for r in await service.by_instrument(spec)]


__all__ = ["router"]
