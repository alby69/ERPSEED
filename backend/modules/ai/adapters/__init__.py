# mypy: disable-error-code="assignment"
"""
AI Adapters - Supporto per molteplici provider LLM.
"""

from .agentmesh import AgentMeshAdapter
from .anthropic import AnthropicAdapter, anthropic_adapter
from .base import LLMAdapter, LLMResponse, StreamingLLMAdapter, ToolCall
from .ollama import OllamaAdapter, ollama_adapter
from .openai import OpenAIAdapter, openai_adapter
from .openrouter import OpenRouterAdapter, openrouter_adapter


def get_adapter(provider: str = None) -> LLMAdapter:
    """
    Factory per ottenere l'adapter corretto.

    Args:
        provider: 'openrouter', 'anthropic', o None per default

    Returns:
        Istanza di LLMAdapter
    """
    if provider is None:
        provider = os.environ.get("LLM_PROVIDER", "openrouter")

    provider = provider.lower()

    if provider == "anthropic":
        return anthropic_adapter
    elif provider == "openrouter":
        return openrouter_adapter
    elif provider == "openai":
        return openai_adapter
    elif provider == "ollama":
        return ollama_adapter
    elif provider == "agentmesh":
        return AgentMeshAdapter()
    else:
        raise ValueError(f"Unknown provider: {provider}")


import os

__all__ = [
    "LLMAdapter",
    "LLMResponse",
    "ToolCall",
    "StreamingLLMAdapter",
    "OpenRouterAdapter",
    "AnthropicAdapter",
    "OpenAIAdapter",
    "OllamaAdapter",
    "openrouter_adapter",
    "anthropic_adapter",
    "openai_adapter",
    "ollama_adapter",
    "AgentMeshAdapter",
    "get_adapter",
]
