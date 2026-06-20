"""
app/handlers/openai_handler.py
-------------------------------
OpenAI provider implementation.

Reads from Settings:
  OPENAI_API_KEY   — required
  OPENAI_API_BASE  — optional (default: https://api.openai.com/v1)
  OPENAI_MODEL     — default model (default: gpt-4o-mini)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.handlers.base import LLMProvider
from app.models.chat import ChatResponse, Message

logger = get_logger(__name__)


class OpenAIHandler(LLMProvider):
    name = "openai"

    def __init__(self) -> None:
        settings = get_settings()
        self._api_key: str = settings.openai_api_key
        self._base_url: str = settings.openai_api_base
        self.default_model: str = settings.openai_model
        logger.info(
            "OpenAI handler initialised | configured=%s | default_model=%s",
            self.is_configured,
            self.default_model,
        )

    # ── Interface implementation ──────────────────────────────────────────────

    @property
    def is_configured(self) -> bool:
        return bool(self._api_key)

    async def chat(
        self,
        messages: List[Message],
        model: str,
        temperature: float,
        max_tokens: Optional[int],
    ) -> ChatResponse:
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise RuntimeError(
                "openai package is not installed. Run: uv add openai"
            ) from exc

        client = AsyncOpenAI(api_key=self._api_key, base_url=self._base_url)

        kwargs: Dict[str, Any] = {
            "model": model,
            "messages": [m.model_dump() for m in messages],
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        logger.info("Sending %d message(s) to OpenAI model '%s'", len(messages), model)
        completion = await client.chat.completions.create(**kwargs)

        choice = completion.choices[0]
        usage: Optional[Dict[str, int]] = None
        if completion.usage:
            usage = {
                "prompt_tokens": completion.usage.prompt_tokens,
                "completion_tokens": completion.usage.completion_tokens,
                "total_tokens": completion.usage.total_tokens,
            }

        return ChatResponse(
            provider=self.name,
            model=completion.model,
            message=Message(
                role=choice.message.role,
                content=choice.message.content or "",
            ),
            usage=usage,
        )
