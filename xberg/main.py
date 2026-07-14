"""Xberg application factory.

Builds and configures the FastAPI application: middleware, CORS, exception
handlers, lifespan hooks and the versioned API router. Kept import-safe so it
can be constructed in tests without external services.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from xberg.api.v1 import api_router
from xberg.core.config import settings
from xberg.core.exceptions import register_exception_handlers
from xberg.core.logging import configure_logging, get_logger

logger = get_logger("xberg.main")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: startup and shutdown hooks.

    Imports the model registry and configures the ORM mappers eagerly so any
    mapping error fails fast at startup rather than on first request, and
    disposes the database connection pool on shutdown.
    """
    from sqlalchemy.orm import configure_mappers

    from xberg.core.database import dispose_engine
    from xberg.core.database import registry  # noqa: F401  (populates metadata)

    configure_logging()
    configure_mappers()
    logger.info("startup", environment=settings.ENVIRONMENT, project=settings.PROJECT_NAME)
    yield
    await dispose_engine()
    logger.info("shutdown")


def create_app() -> FastAPI:
    """Construct and return the configured FastAPI application."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version="0.1.0",
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    # --- Middleware ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    if settings.ALLOWED_HOSTS != ["*"]:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

    # --- Error handling ---
    register_exception_handlers(app)

    # --- Routes ---
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health", tags=["meta"], summary="Root liveness probe")
    async def root_health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
