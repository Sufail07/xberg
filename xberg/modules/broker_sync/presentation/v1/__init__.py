"""Broker-sync API router (v1).

Manage auto-sync connections: list, inspect, enable/disable, trigger an immediate
sync (enqueued to Celery), and review sync-job history. Reads require an active
session; state changes require the ``broker_sync:write`` permission.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from xberg.core.logging import get_logger
from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, require_permissions
from xberg.modules.broker_sync.presentation.v1.dependencies import BrokerSyncServiceDep
from xberg.modules.broker_sync.presentation.v1.schemas import (
    ConnectionResponse,
    SetEnabledRequest,
    SyncJobResponse,
    SyncTriggeredResponse,
)
from xberg.modules.users.infrastructure.models import User

router = APIRouter()
logger = get_logger("xberg.broker_sync")

WriteUser = Annotated[User, Depends(require_permissions("broker_sync:write"))]


@router.get(
    "/connections",
    response_model=list[ConnectionResponse],
    summary="List my broker connections",
)
async def list_connections(
    user: ActiveUser, service: BrokerSyncServiceDep
) -> list[ConnectionResponse]:
    conns = await service.list_connections(user.id)
    return [ConnectionResponse.model_validate(c) for c in conns]


@router.get(
    "/connections/{connection_id}",
    response_model=ConnectionResponse,
    summary="Get a broker connection",
)
async def get_connection(
    connection_id: uuid.UUID, user: ActiveUser, service: BrokerSyncServiceDep
) -> ConnectionResponse:
    return ConnectionResponse.model_validate(
        await service.get_connection(user.id, connection_id)
    )


@router.put(
    "/connections/{connection_id}/enabled",
    response_model=ConnectionResponse,
    summary="Enable or disable auto-sync",
)
async def set_enabled(
    connection_id: uuid.UUID,
    body: SetEnabledRequest,
    user: WriteUser,
    service: BrokerSyncServiceDep,
) -> ConnectionResponse:
    return ConnectionResponse.model_validate(
        await service.set_enabled(user.id, connection_id, body.enabled)
    )


@router.post(
    "/connections/{connection_id}/sync",
    response_model=SyncTriggeredResponse,
    summary="Trigger an immediate sync",
)
async def trigger_sync(
    connection_id: uuid.UUID, user: WriteUser, service: BrokerSyncServiceDep
) -> SyncTriggeredResponse:
    validated = await service.trigger_sync(user.id, connection_id)
    task_id: str | None = None
    enqueued = False
    try:
        from xberg.workers.tasks import run_account_sync

        result = run_account_sync.delay(str(validated))
        task_id = result.id
        enqueued = True
    except Exception as exc:  # pragma: no cover - broker transport unavailable
        # Degrade gracefully: the periodic poller will still pick it up.
        logger.warning("sync_enqueue_failed", connection_id=str(validated), error=str(exc))
    return SyncTriggeredResponse(
        connection_id=validated, enqueued=enqueued, task_id=task_id
    )


@router.get(
    "/connections/{connection_id}/jobs",
    response_model=list[SyncJobResponse],
    summary="Sync-job history",
)
async def list_jobs(
    connection_id: uuid.UUID, user: ActiveUser, service: BrokerSyncServiceDep
) -> list[SyncJobResponse]:
    jobs = await service.list_jobs(user.id, connection_id)
    return [SyncJobResponse.model_validate(j) for j in jobs]


__all__ = ["router"]
