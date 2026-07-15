"""Anthropic API provider for Decision Task."""

import json
import os
import urllib.error
import urllib.request

from _config import DEFAULT_ANTHROPIC_MODEL

from .base import LLMProvider


class AnthropicProvider(LLMProvider):
    """LLM provider using Anthropic's Claude API."""

    def __init__(self):
        """Initialize Anthropic provider."""
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")
        self.model = os.environ.get(
            "DECISION_ANTHROPIC_MODEL", DEFAULT_ANTHROPIC_MODEL
        )

    def evaluate_cases(self, prompt: str) -> str:
        """Evaluate cases using Anthropic's Claude API.

        Args:
            prompt: Full evaluation prompt with cases and evidence

        Returns:
            JSON string from Claude

        Raises:
            RuntimeError: If API call fails or API key is missing
        """
        if not self.api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY environment variable not set"
            )

        payload = json.dumps(
            {
                "model": self.model,
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}],
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=payload,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
                "accept": "application/json",
            },
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                resp_data = json.loads(response.read().decode("utf-8"))
                content = resp_data["content"][0]["text"].strip()
                return content
        except urllib.error.HTTPError as e:
            raise RuntimeError(
                f"HTTP error from Anthropic API: {e.code} {e.reason}\n"
                f"Response: {e.read().decode()}"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to call Anthropic API: {e}")
