"""CSV import API router (v1).

Lifecycle: upload (multipart) → preview → optional remap → commit. Plus batch
listing and the available broker templates. Uploads/commits require the
``csv_import:write`` permission; reads require an active session. A 10 MB upload
cap protects the API process.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, require_permissions
from xberg.modules.csv_import.application.dto import UploadCommand
from xberg.modules.csv_import.domain.exceptions import MalformedCsvError
from xberg.modules.csv_import.infrastructure.adapters.templates import list_templates
from xberg.modules.csv_import.presentation.v1.dependencies import CsvImportServiceDep
from xberg.modules.csv_import.presentation.v1.schemas import (
    BatchPreviewResponse,
    BatchSummaryResponse,
    CommitResponse,
    TemplateResponse,
    UpdateMappingRequest,
)
from xberg.modules.users.infrastructure.models import User

router = APIRouter()

WriteUser = Annotated[User, Depends(require_permissions("csv_import:write"))]

_MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


@router.get(
    "/templates", response_model=list[TemplateResponse], summary="List broker templates"
)
async def templates(user: ActiveUser) -> list[TemplateResponse]:
    return [TemplateResponse(key=t.key, label=t.label) for t in list_templates()]


@router.post(
    "/upload",
    response_model=BatchPreviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a CSV and get a mapped preview",
)
async def upload(
    user: WriteUser,
    service: CsvImportServiceDep,
    account_id: Annotated[uuid.UUID, Form()],
    file: Annotated[UploadFile, File()],
    broker_template: Annotated[str | None, Form()] = None,
) -> BatchPreviewResponse:
    raw = await file.read(_MAX_UPLOAD_BYTES + 1)
    if len(raw) > _MAX_UPLOAD_BYTES:
        raise MalformedCsvError("File exceeds the 10 MB upload limit.")
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise MalformedCsvError("File must be UTF-8 encoded text.") from exc

    preview = await service.upload(
        user.id,
        UploadCommand(
            account_id=account_id,
            filename=file.filename or "import.csv",
            content=content,
            broker_template=broker_template,
        ),
    )
    return BatchPreviewResponse.model_validate(preview)


@router.get(
    "/batches", response_model=list[BatchSummaryResponse], summary="List import batches"
)
async def list_batches(
    user: ActiveUser, service: CsvImportServiceDep
) -> list[BatchSummaryResponse]:
    batches = await service.list_batches(user.id)
    return [BatchSummaryResponse.model_validate(b) for b in batches]


@router.get(
    "/batches/{batch_id}",
    response_model=BatchPreviewResponse,
    summary="Get a batch preview",
)
async def get_batch(
    batch_id: uuid.UUID, user: ActiveUser, service: CsvImportServiceDep
) -> BatchPreviewResponse:
    preview = await service.get_preview(user.id, batch_id)
    return BatchPreviewResponse.model_validate(preview)


@router.put(
    "/batches/{batch_id}/mapping",
    response_model=BatchPreviewResponse,
    summary="Override the column mapping and re-preview",
)
async def update_mapping(
    batch_id: uuid.UUID,
    body: UpdateMappingRequest,
    user: WriteUser,
    service: CsvImportServiceDep,
) -> BatchPreviewResponse:
    preview = await service.update_mapping(user.id, batch_id, body.column_mapping)
    return BatchPreviewResponse.model_validate(preview)


@router.post(
    "/batches/{batch_id}/commit",
    response_model=CommitResponse,
    summary="Commit valid rows to trades (atomic)",
)
async def commit(
    batch_id: uuid.UUID, user: WriteUser, service: CsvImportServiceDep
) -> CommitResponse:
    result = await service.commit(user.id, batch_id)
    return CommitResponse.model_validate(result)


__all__ = ["router"]
