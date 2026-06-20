"""
app/routes/models.py
--------------------
GET /models — list available models for the active provider.
"""

from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, Request

from app.handlers.registry import get_supported_providers

router = APIRouter(tags=["Meta"])

# Static catalogue — extend as providers/models are added
_MODEL_CATALOGUE: Dict[str, List[Dict[str, str]]] = {
    "openai": [
        {"id": "gpt-4o",       "description": "Most capable GPT-4o"},
        {"id": "gpt-4o-mini",  "description": "Faster, cheaper GPT-4o"},
        {"id": "gpt-4-turbo",  "description": "GPT-4 Turbo"},
        {"id": "gpt-3.5-turbo","description": "Legacy GPT-3.5"},
    ],
    "gemini": [
        {"id": "gemini-1.5-pro",       "description": "Gemini 1.5 Pro"},
        {"id": "gemini-1.5-flash",     "description": "Gemini 1.5 Flash (fast & cheap)"},
        {"id": "gemini-2.0-flash-exp", "description": "Gemini 2.0 Flash (experimental)"},
    ],
}


@router.get("/models", summary="List models")
async def list_models(request: Request) -> Dict[str, Any]:
    """
    Returns the models available for the currently active provider,
    plus the full list of supported providers.
    """
    provider = request.app.state.llm_provider
    return {
        "active_provider": provider.name,
        "supported_providers": get_supported_providers(),
        "models": _MODEL_CATALOGUE.get(provider.name, []),
    }
