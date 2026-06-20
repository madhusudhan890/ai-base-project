"""
app/handlers/base.py
--------------------
Abstract base class (interface) that every LLM provider handler must implement.
Adding a new provider = subclass LLMProvider + register it in registry.py.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from app.models.chat import ChatRequest, ChatResponse, Message


class LLMProvider(ABC):
    """
    Abstract LLM provider interface.

    Concrete implementations live in the same `handlers/` package.
    Each provider is responsible only for:
      - Verifying its own credentials (is_configured)
      - Translating the normalised ChatRequest into a provider API call
      - Translating the provider response back into ChatResponse
    """

    #: Short identifier string, used by the registry and in responses.
    name: str = "base"

    #: The default model to use when the caller does not specify one.
    default_model: str = ""

    # ── Abstract interface ────────────────────────────────────────────────────

    @property
    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if all required credentials are present and non-empty."""

    @abstractmethod
    async def chat(
        self,
        messages: List[Message],
        model: str,
        temperature: float,
        max_tokens: Optional[int],
    ) -> ChatResponse:
        """
        Send a conversation to the provider and return a normalised ChatResponse.

        Parameters
        ----------
        messages:    Full conversation history.
        model:       Model ID (already resolved to a non-None value by the router).
        temperature: Sampling temperature in [0, 2].
        max_tokens:  Upper bound on generated tokens; None means provider default.
        """
