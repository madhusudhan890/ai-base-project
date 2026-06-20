"""
app/server.py
-------------
FastAPI application factory.

`create_app()` is the single source of truth for the application object.
It wires together:
  - Settings
  - Logging
  - Middleware
  - Provider (stored on app.state for DI)
  - Routers
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.handlers.registry import build_provider
from app.routes.chat import router as chat_router
from app.routes.health import router as health_router
from app.routes.models import router as models_router

logger = get_logger(__name__)


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Startup / shutdown logic.

    Everything before `yield` runs on startup;
    everything after `yield` runs on shutdown.
    """
    settings = get_settings()

    # Initialise logging first so every subsequent log is formatted correctly
    configure_logging(settings.log_level)

    # Build and store the LLM provider on app state
    logger.info("Starting AI Base Project v%s", settings.app_version)
    app.state.llm_provider = build_provider()
    logger.info(
        "Provider ready: %s (configured=%s)",
        app.state.llm_provider.name,
        app.state.llm_provider.is_configured,
    )

    yield

    # Shutdown
    logger.info("AI Base Project shutting down.")


def create_app() -> FastAPI:
    """Construct and return the configured FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_title,
        description=settings.app_description,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=_lifespan,
    )

    # ── Middleware ────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────────
    app.include_router(health_router)
    app.include_router(chat_router)
    app.include_router(models_router)

    return app
