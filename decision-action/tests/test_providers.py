#!/usr/bin/env python3
"""Tests for LLM provider strategy pattern."""

import sys
import json
import os
from pathlib import Path

# Add src and src/providers to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent / "src" / "providers"))

from providers import get_provider, AnthropicProvider, LLMProvider
from providers.base import LLMProvider as BaseLLMProvider


def test_llm_provider_is_abstract():
    """Test that LLMProvider is abstract base class."""
    # Should not be instantiable directly
    try:
        provider = BaseLLMProvider()
        assert False, "Should not be able to instantiate abstract LLMProvider"
    except TypeError:
        pass  # Expected
    print("✓ test_llm_provider_is_abstract passed")


def test_anthropic_provider_subclasses():
    """Test that AnthropicProvider is an LLMProvider."""
    provider = AnthropicProvider()
    assert isinstance(provider, BaseLLMProvider), "AnthropicProvider should subclass LLMProvider"
    print("✓ test_anthropic_provider_subclasses passed")


def test_get_provider_anthropic():
    """Test factory returns AnthropicProvider for anthropic."""
    provider = get_provider("anthropic")
    assert isinstance(provider, AnthropicProvider), f"Should return AnthropicProvider, got {type(provider)}"
    print("✓ test_get_provider_anthropic passed")


def test_get_provider_offline():
    """Test factory returns None for offline mode."""
    provider = get_provider("none")
    assert provider is None, f"Offline provider should be None, got {provider}"
    print("✓ test_get_provider_offline passed")


def test_get_provider_openai():
    """Test factory handles openai provider gracefully.

    Since openai package may not be installed, we expect ImportError.
    In production with openai installed, this would return OpenAIProvider.
    """
    try:
        provider = get_provider("openai")
        # If openai package is installed, it will raise RuntimeError for missing API key
        assert False, "Should raise ImportError (openai not installed) or RuntimeError (missing API key)"
    except ImportError as e:
        assert "openai" in str(e).lower(), f"Error should mention openai package: {e}"
    except RuntimeError as e:
        assert "OPENAI_API_KEY" in str(e), f"Error should mention API key: {e}"
    print("✓ test_get_provider_openai passed")


def test_get_provider_unknown():
    """Test factory raises ValueError for unknown provider."""
    try:
        provider = get_provider("unknown-llm")
        assert False, "Should raise ValueError for unknown provider"
    except ValueError as e:
        assert "Unknown" in str(e), f"Error should mention unknown: {e}"
    print("✓ test_get_provider_unknown passed")


def test_anthropic_provider_missing_api_key():
    """Test AnthropicProvider raises RuntimeError when API key is missing."""
    # Save current env
    old_key = os.environ.get("ANTHROPIC_API_KEY")

    # Remove API key
    if "ANTHROPIC_API_KEY" in os.environ:
        del os.environ["ANTHROPIC_API_KEY"]

    provider = AnthropicProvider()

    try:
        provider.evaluate_cases("test prompt")
        assert False, "Should raise RuntimeError for missing API key"
    except RuntimeError as e:
        assert "ANTHROPIC_API_KEY" in str(e), f"Error should mention API key: {e}"
    finally:
        # Restore API key if it existed
        if old_key:
            os.environ["ANTHROPIC_API_KEY"] = old_key

    print("✓ test_anthropic_provider_missing_api_key passed")


def test_anthropic_provider_has_evaluate_cases():
    """Test AnthropicProvider has evaluate_cases method."""
    provider = AnthropicProvider()
    assert hasattr(provider, "evaluate_cases"), "AnthropicProvider should have evaluate_cases method"
    assert callable(provider.evaluate_cases), "evaluate_cases should be callable"
    print("✓ test_anthropic_provider_has_evaluate_cases passed")




if __name__ == "__main__":
    print("\n--- Running provider strategy tests ---\n")

    test_llm_provider_is_abstract()
    test_anthropic_provider_subclasses()
    test_get_provider_anthropic()
    test_get_provider_offline()
    test_get_provider_openai()
    test_get_provider_unknown()
    test_anthropic_provider_missing_api_key()
    test_anthropic_provider_has_evaluate_cases()

    print("\n✅ All provider tests passed!\n")
