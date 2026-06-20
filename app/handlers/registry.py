"""
app/handlers/registry.py
------------------------
Provider registry + factory.

To add a new provider:
  1. Implement LLMProvider in a new file under handlers/
  2. Import the class here and add it to _REGISTRY

The factory is called once at app startup; the resolved instance is stored
on the app state and injected into routes via FastAPI dependency injection.
"""

from __future__ import annotations

from typing import Dict, Type

from app.core.config import get_settings
from app.core.logging import get_logger
from app.handlers.base import LLMProvider
from app.handlers.gemini_handler import GeminiHandler
from app.handlers.openai_handler import OpenAIHandler

logger = get_logger(__name__)

# ── Registry ──────────────────────────────────────────────────────────────────
# Maps the LLM_PROVIDER env value to its concrete handler class.
_REGISTRY: Dict[str, Type[LLMProvider]] = {
    OpenAIHandler.name: OpenAIHandler,
    GeminiHandler.name: GeminiHandler,
}


def build_provider() -> LLMProvider:
    """
    Instantiate and return the LLM provider selected by LLM_PROVIDER in .env.

    Raises
    ------
    ValueError  — if LLM_PROVIDER names an unknown provider.
    """
    settings = get_settings()
    provider_name = settings.llm_provider

    handler_cls = _REGISTRY.get(provider_name)
    if handler_cls is None:
        supported = ", ".join(_REGISTRY.keys())
        raise ValueError(
            f"Unknown LLM_PROVIDER='{provider_name}'. "
            f"Supported providers: {supported}"
        )

    logger.info("Building LLM provider: '%s'", provider_name)
    return handler_cls()


def get_supported_providers() -> list[str]:
    """Return the list of registered provider names."""
    return list(_REGISTRY.keys())
