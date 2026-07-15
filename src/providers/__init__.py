"""LLM Provider abstraction for Decision Task.

Pluggable providers allow easy support for multiple LLM backends
(Anthropic, OpenAI, etc.) without changing core decision logic.
"""

from .base import LLMProvider
from .anthropic import AnthropicProvider

# OpenAI is imported lazily to avoid requiring openai package
# unless explicitly requested


def get_provider(provider_name: str) -> LLMProvider | None:
    """Factory function to get LLM provider by name.

    Args:
        provider_name: "anthropic", "openai", or "none" (offline)

    Returns:
        LLMProvider instance or None for offline mode

    Raises:
        ValueError: If provider_name is unknown
        ImportError: If required provider dependencies are missing
    """
    if provider_name == "anthropic":
        return AnthropicProvider()
    elif provider_name == "openai":
        # Lazy import to avoid requiring openai package unless used
        try:
            from .openai import OpenAIProvider
            return OpenAIProvider()
        except ImportError as e:
            raise ImportError(
                f"OpenAI provider requires 'openai' package. "
                f"Install with: pip install openai"
            ) from e
    elif provider_name == "none":
        return None
    else:
        raise ValueError(
            f"Unknown LLM provider: {provider_name}. "
            f"Supported: anthropic, openai, none"
        )


__all__ = ["LLMProvider", "AnthropicProvider", "get_provider"]
