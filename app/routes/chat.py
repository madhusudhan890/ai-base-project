"""
app/routes/chat.py
------------------
POST /chat/completions — main chat endpoint.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.core.logging import get_logger
from app.handlers.base import LLMProvider
from app.models.chat import ChatRequest, ChatResponse
from app.routes.dependencies import get_provider

logger = get_logger(__name__)

router = APIRouter(tags=["Chat"])


@router.post(
    "/chat/completions",
    response_model=ChatResponse,
    summary="Chat completion",
)
async def chat_completions(
    payload: ChatRequest,
    provider: LLMProvider = Depends(get_provider),
) -> ChatResponse:
    """
    Send a list of messages to the active LLM provider and receive a reply.

    - **messages** — conversation history; at least one entry required.
    - **model** — optional model override; defaults to the provider's env setting.
    - **temperature** — sampling temperature in [0, 2].
    - **max_tokens** — cap on generated tokens (omit to use provider default).
    """
    # Resolve model: request payload > provider env default
    model = payload.model or getattr(provider, "default_model", None)
    if not model:
        raise HTTPException(
            status_code=422,
            detail="No model specified and no default configured in .env.",
        )

    logger.info(
        "Chat request | provider=%s | model=%s | messages=%d",
        provider.name,
        model,
        len(payload.messages),
    )

    try:
        return await provider.chat(
            messages=payload.messages,
            model=model,
            temperature=payload.temperature,
            max_tokens=payload.max_tokens,
        )
    except Exception as exc:
        logger.exception("Chat error: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
