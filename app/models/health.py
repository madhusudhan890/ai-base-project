"""
app/models/health.py
--------------------
Pydantic schema for the health-check endpoint.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["healthy"])
    provider: str = Field(..., description="Active LLM provider.")
    model: str = Field(..., description="Default model for the active provider.")
    configured: bool = Field(
        ..., description="True if the provider's API key is present."
    )
