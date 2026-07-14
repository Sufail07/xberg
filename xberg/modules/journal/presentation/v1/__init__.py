"""Journal & tags API routers (v1).

Two routers are exported: ``router`` for per-trade journaling (mounted under
``/trades/{trade_id}/journal``) and ``tags_router`` for the user's tag library
(mounted at ``/tags``). Reads need an active session; writes need
``journal:write``.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status

from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, require_permissions
from xberg.modules.journal.application.dto import (
    CreateTagCommand,
    ScreenshotUploadRequest,
    UpsertJournalCommand,
)
from xberg.modules.journal.presentation.v1.dependencies import JournalServiceDep
from xberg.modules.journal.presentation.v1.schemas import (
    CreateTagRequest,
    JournalResponse,
    MessageResponse,
    ScreenshotUploadRequestSchema,
    ScreenshotUploadResponse,
    SetTradeTagsRequest,
    TagResponse,
    UpsertJournalRequest,
)
from xberg.modules.users.infrastructure.models import User

router = APIRouter()
tags_router = APIRouter()

WriteUser = Annotated[User, Depends(require_permissions("journal:write"))]


# --- Per-trade journal (mounted under /trades/{trade_id}/journal) -----------
@router.get(
    "/{trade_id}/journal", response_model=JournalResponse, summary="Get a trade's journal"
)
async def get_journal(
    trade_id: uuid.UUID, user: ActiveUser, service: JournalServiceDep
) -> JournalResponse:
    view = await service.get(user.id, trade_id)
    return JournalResponse.model_validate(view)


@router.put(
    "/{trade_id}/journal",
    response_model=JournalResponse,
    summary="Create or update a trade's journal",
)
async def upsert_journal(
    trade_id: uuid.UUID,
    body: UpsertJournalRequest,
    user: WriteUser,
    service: JournalServiceDep,
) -> JournalResponse:
    view = await service.upsert(
        user.id,
        trade_id,
        UpsertJournalCommand(
            notes=body.notes,
            emotion=body.emotion,
            market_condition=body.market_condition,
            rating=body.rating,
            confluences_met=body.confluences_met,
            tradingview_url=body.tradingview_url,
            screenshot_keys=body.screenshot_keys,
        ),
    )
    return JournalResponse.model_validate(view)


@router.post(
    "/{trade_id}/journal/screenshots/upload-url",
    response_model=ScreenshotUploadResponse,
    summary="Get a presigned URL to upload a chart screenshot",
)
async def screenshot_upload_url(
    trade_id: uuid.UUID,
    body: ScreenshotUploadRequestSchema,
    user: WriteUser,
    service: JournalServiceDep,
) -> ScreenshotUploadResponse:
    target = await service.request_screenshot_upload(
        user.id,
        trade_id,
        ScreenshotUploadRequest(filename=body.filename, content_type=body.content_type),
    )
    return ScreenshotUploadResponse(
        key=target.key, upload_url=target.upload_url, expires_in=target.expires_in
    )


@router.get(
    "/{trade_id}/tags", response_model=list[TagResponse], summary="List a trade's tags"
)
async def get_trade_tags(
    trade_id: uuid.UUID, user: ActiveUser, service: JournalServiceDep
) -> list[TagResponse]:
    tags = await service.tags_for_trade(user.id, trade_id)
    return [TagResponse.model_validate(t) for t in tags]


@router.put(
    "/{trade_id}/tags",
    response_model=list[TagResponse],
    summary="Replace a trade's tags",
)
async def set_trade_tags(
    trade_id: uuid.UUID,
    body: SetTradeTagsRequest,
    user: WriteUser,
    service: JournalServiceDep,
) -> list[TagResponse]:
    tags = await service.set_trade_tags(user.id, trade_id, body.tag_ids)
    return [TagResponse.model_validate(t) for t in tags]


# --- Tag library (mounted at /tags) -----------------------------------------
@tags_router.get("", response_model=list[TagResponse], summary="List my tags")
async def list_tags(user: ActiveUser, service: JournalServiceDep) -> list[TagResponse]:
    tags = await service.list_tags(user.id)
    return [TagResponse.model_validate(t) for t in tags]


@tags_router.post(
    "",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a tag",
)
async def create_tag(
    body: CreateTagRequest, user: WriteUser, service: JournalServiceDep
) -> TagResponse:
    tag = await service.create_tag(
        user.id, CreateTagCommand(name=body.name, category=body.category, color=body.color)
    )
    return TagResponse.model_validate(tag)


@tags_router.delete(
    "/{tag_id}", response_model=MessageResponse, summary="Delete a tag"
)
async def delete_tag(
    tag_id: uuid.UUID, user: WriteUser, service: JournalServiceDep
) -> MessageResponse:
    await service.delete_tag(user.id, tag_id)
    return MessageResponse(message="Tag deleted.")


__all__ = ["router", "tags_router"]
