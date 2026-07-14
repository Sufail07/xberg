"""API v1 router aggregation.

Each module contributes its router here as it is implemented in later steps.
For Step 1 the aggregate router carries only the health/meta endpoints so the
application boots and serves OpenAPI.
"""

from __future__ import annotations

from fastapi import APIRouter

from xberg.core.config import settings
from xberg.modules.auth.presentation.v1 import router as auth_router
from xberg.modules.analytics.presentation.v1 import router as analytics_router
from xberg.modules.broker_sync.presentation.v1 import router as broker_sync_router
from xberg.modules.csv_import.presentation.v1 import router as csv_import_router
from xberg.modules.journal.presentation.v1 import router as journal_router
from xberg.modules.journal.presentation.v1 import tags_router
from xberg.modules.trades.presentation.v1 import router as trades_router
from xberg.modules.trading_accounts.presentation.v1 import router as trading_accounts_router
from xberg.modules.users.presentation.v1 import router as users_router

api_router = APIRouter()


@api_router.get("/health", tags=["meta"], summary="Liveness probe")
async def health() -> dict[str, str]:
    """Return service liveness. Used by orchestrators and load balancers."""
    return {"status": "ok"}


@api_router.get("/version", tags=["meta"], summary="Service version & environment")
async def version() -> dict[str, str]:
    """Return the running service version and environment."""
    return {"name": settings.PROJECT_NAME, "version": "0.1.0", "environment": settings.ENVIRONMENT}


# Module routers are included as they land.
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(
    trading_accounts_router, prefix="/trading-accounts", tags=["trading-accounts"]
)
api_router.include_router(trades_router, prefix="/trades", tags=["trades"])
# Journal endpoints are nested under a trade; tags are a top-level library.
api_router.include_router(journal_router, prefix="/trades", tags=["journal"])
api_router.include_router(tags_router, prefix="/tags", tags=["tags"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
api_router.include_router(csv_import_router, prefix="/csv-import", tags=["csv-import"])
api_router.include_router(broker_sync_router, prefix="/broker-sync", tags=["broker-sync"])

__all__ = ["api_router"]
