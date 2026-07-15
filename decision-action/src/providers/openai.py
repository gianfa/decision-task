"""OpenAI Responses API provider for Decision Task."""

import json
import os

from _config import DEFAULT_OPENAI_MODEL

from .base import LLMProvider

try:
    from openai import OpenAI
except ImportError:
    raise ImportError(
        "OpenAI provider requires 'openai' package. "
        "Install with: pip install openai"
    )


class OpenAIProvider(LLMProvider):
    """LLM provider using OpenAI's Responses API.

    Uses the new Responses API (v1/responses) for better support of
    complex prompts and document handling.

    Supports:
    - GPT-4 Turbo
    - GPT-4o
    - GPT-4o mini
    - And other OpenAI models that support Responses API
    """

    def __init__(self):
        """Initialize OpenAI provider.

        Requires OPENAI_API_KEY environment variable.
        Model defaults to gpt-4-turbo; override with DECISION_OPENAI_MODEL env var.

        Raises:
            RuntimeError: If OPENAI_API_KEY is not set
        """
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY environment variable not set"
            )

        self.client = OpenAI(api_key=api_key)
        self.model = os.environ.get("DECISION_OPENAI_MODEL", DEFAULT_OPENAI_MODEL)

    def evaluate_cases(self, prompt: str) -> str:
        """Evaluate cases using OpenAI's Responses API.

        Args:
            prompt: Full evaluation prompt with cases and evidence

        Returns:
            JSON string from OpenAI (response.output_text)

        Raises:
            RuntimeError: If API call fails
        """
        try:
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": prompt,
                            }
                        ],
                    }
                ],
            )
            # OpenAI Responses API returns response.output_text
            return response.output_text
        except Exception as e:
            raise RuntimeError(f"Failed to call OpenAI Responses API: {e}")
