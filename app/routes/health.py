"""
app/routes/health.py
--------------------
GET /health — liveness/readiness probe.
"""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.models.health import HealthResponse

router = APIRouter(tags=["Meta"])


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check(request: Request) -> HealthResponse:
    """
    Returns the service status and information about the active LLM provider.

    Use this endpoint as a liveness/readiness probe.
    """
    provider = request.app.state.llm_provider
    return HealthResponse(
        status="healthy",
        provider=provider.name,
        model=getattr(provider, "default_model", "unknown"),
        configured=provider.is_configured,
    )
