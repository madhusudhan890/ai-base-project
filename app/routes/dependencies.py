"""
app/routes/dependencies.py
--------------------------
FastAPI dependency functions shared across routes.

The LLM provider is resolved once at startup and stored on `app.state`.
Routes declare `provider: LLMProvider = Depends(get_provider)` to receive it.
"""

from __future__ import annotations

from fastapi import HTTPException, Request

from app.handlers.base import LLMProvider


async def get_provider(request: Request) -> LLMProvider:
    """
    FastAPI dependency — returns the active LLMProvider from app state.

    Raises HTTP 503 if the provider's API key is missing.
    """
    provider: LLMProvider = request.app.state.llm_provider
    if not provider.is_configured:
        raise HTTPException(
            status_code=503,
            detail=(
                f"Provider '{provider.name}' is not configured. "
                "Set the corresponding API key in your .env file."
            ),
        )
    return provider
