"""
app/handlers/gemini_handler.py
-------------------------------
Google Gemini provider implementation using the modern google-genai SDK.

Reads from Settings:
  GEMINI_API_KEY — required
  GEMINI_MODEL   — default model (default: gemini-2.5-flash)

Notes
-----
* Uses the new `google.genai` SDK instead of the deprecated `google.generativeai`.
* The new SDK supports native async (`client.aio`), so we no longer need the thread pool hack!
* Gemini uses "model" as the assistant role (not "assistant").
* System prompts are passed via `system_instruction` in the config.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.core.logging import get_logger
from app.handlers.base import LLMProvider
from app.models.chat import ChatResponse, Message

logger = get_logger(__name__)


class GeminiHandler(LLMProvider):
    name = "gemini"

    def __init__(self) -> None:
        settings = get_settings()
        self._api_key: str = settings.gemini_api_key
        self.default_model: str = settings.gemini_model
        logger.info(
            "Gemini handler initialised | configured=%s | default_model=%s",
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
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError(
                "google-genai package is not installed. Run: uv add google-genai"
            ) from exc

        client = genai.Client(api_key=self._api_key)

        # Split system prompts from conversational turns
        system_parts: List[str] = []
        contents: List[types.Content] = []

        for msg in messages:
            if msg.role == "system":
                system_parts.append(msg.content)
            else:
                gemini_role = "model" if msg.role == "assistant" else "user"
                contents.append(
                    types.Content(
                        role=gemini_role,
                        parts=[types.Part.from_text(text=msg.content)]
                    )
                )

        if not contents:
            raise ValueError("No user/assistant messages found; only system prompts were provided.")

        config = types.GenerateContentConfig(
            temperature=temperature,
        )
        if system_parts:
            config.system_instruction = "\n".join(system_parts)
        if max_tokens is not None:
            config.max_output_tokens = max_tokens

        logger.info("Sending %d turn(s) to Gemini model '%s'", len(contents), model)

        # Native async call! No thread pool needed anymore
        response = await client.aio.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )

        return ChatResponse(
            provider=self.name,
            model=model,
            message=Message(role="assistant", content=response.text or ""),
            usage=None,
        )
