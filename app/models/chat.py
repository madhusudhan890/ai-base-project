"""
app/models/chat.py
------------------
Pydantic schemas for the Chat endpoints.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class Message(BaseModel):
    """A single conversation turn."""

    role: str = Field(
        default="user",
        description="One of: system | user | assistant",
        examples=["user", "assistant", "system"],
    )
    content: str = Field(..., description="The text content of the message.")


class ChatRequest(BaseModel):
    """Payload accepted by POST /chat/completions."""

    messages: List[Message] = Field(
        ...,
        min_length=1,
        description="Conversation history — must contain at least one message.",
    )
    model: Optional[str] = Field(
        default=None,
        description="Model ID override. Falls back to the provider's env default.",
    )
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="Sampling temperature (0 = deterministic, 2 = very random).",
    )
    max_tokens: Optional[int] = Field(
        default=None,
        ge=1,
        description="Maximum tokens to generate. None = provider default.",
    )


class ChatResponse(BaseModel):
    """Normalised response returned by every provider."""

    provider: str = Field(..., description="Active LLM provider name.")
    model: str = Field(..., description="Exact model ID used for this request.")
    message: Message = Field(..., description="The assistant's reply.")
    usage: Optional[Dict[str, int]] = Field(
        default=None,
        description="Token usage stats when available (prompt / completion / total).",
    )
