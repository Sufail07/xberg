"""Trading-accounts API router (v1).

CRUD over a user's trading accounts plus a portfolio summary. Read endpoints
require an active session; write endpoints additionally require the
``trading_accounts:write`` permission (RBAC). Broker credentials are write-only
and never returned.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status

from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, require_permissions
from xberg.modules.trading_accounts.application.dto import (
    CreateAccountCommand,
    UpdateAccountCommand,
)
from xberg.modules.trading_accounts.presentation.v1.dependencies import (
    TradingAccountServiceDep,
)
from xberg.modules.trading_accounts.presentation.v1.schemas import (
    AccountResponse,
    CreateAccountRequest,
    MessageResponse,
    PortfolioResponse,
    UpdateAccountRequest,
    UpdateCredentialsRequest,
)
from xberg.modules.users.infrastructure.models import User

router = APIRouter()

# RBAC guards reused from the auth module.
WriteUser = Annotated[User, Depends(require_permissions("trading_accounts:write"))]


@router.get("", response_model=list[AccountResponse], summary="List my trading accounts")
async def list_accounts(
    user: ActiveUser, service: TradingAccountServiceDep
) -> list[AccountResponse]:
    accounts = await service.list(user.id)
    return [AccountResponse.model_validate(a) for a in accounts]


@router.get("/portfolio", response_model=PortfolioResponse, summary="Portfolio summary")
async def portfolio(
    user: ActiveUser, service: TradingAccountServiceDep
) -> PortfolioResponse:
    summary = await service.portfolio(user.id)
    return PortfolioResponse.model_validate(summary)


@router.post(
    "",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a trading account",
)
async def create_account(
    body: CreateAccountRequest, user: WriteUser, service: TradingAccountServiceDep
) -> AccountResponse:
    account = await service.create(
        user.id,
        user.plan_tier,
        CreateAccountCommand(
            name=body.name,
            platform=body.platform,
            account_type=body.account_type,
            currency=body.currency,
            initial_balance=body.initial_balance,
            server=body.server,
            external_account_id=body.external_account_id,
            credentials=body.credentials,
        ),
    )
    return AccountResponse.model_validate(account)


@router.get("/{account_id}", response_model=AccountResponse, summary="Get one account")
async def get_account(
    account_id: uuid.UUID, user: ActiveUser, service: TradingAccountServiceDep
) -> AccountResponse:
    account = await service.get(user.id, account_id)
    return AccountResponse.model_validate(account)


@router.patch("/{account_id}", response_model=AccountResponse, summary="Update an account")
async def update_account(
    account_id: uuid.UUID,
    body: UpdateAccountRequest,
    user: WriteUser,
    service: TradingAccountServiceDep,
) -> AccountResponse:
    account = await service.update(
        user.id,
        account_id,
        UpdateAccountCommand(
            name=body.name,
            account_type=body.account_type,
            currency=body.currency,
            initial_balance=body.initial_balance,
            current_balance=body.current_balance,
            server=body.server,
        ),
    )
    return AccountResponse.model_validate(account)


@router.put(
    "/{account_id}/credentials",
    response_model=AccountResponse,
    summary="Replace broker credentials",
)
async def update_credentials(
    account_id: uuid.UUID,
    body: UpdateCredentialsRequest,
    user: WriteUser,
    service: TradingAccountServiceDep,
) -> AccountResponse:
    account = await service.update_credentials(user.id, account_id, body.credentials)
    return AccountResponse.model_validate(account)


@router.delete(
    "/{account_id}", response_model=MessageResponse, summary="Delete an account"
)
async def delete_account(
    account_id: uuid.UUID, user: WriteUser, service: TradingAccountServiceDep
) -> MessageResponse:
    await service.delete(user.id, account_id)
    return MessageResponse(message="Trading account deleted.")


__all__ = ["router"]
