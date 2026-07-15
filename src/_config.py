"""Configuration defaults for the Decision Action."""

DEFAULT_ANTHROPIC_MODEL: str = "claude-haiku-4-5"
"""Default Anthropic model used for semantic decision evaluation."""

DEFAULT_OPENAI_MODEL: str = "gpt-4-turbo"
"""Default OpenAI model used for semantic decision evaluation."""

DEFAULT_MAX_EVIDENCE_CHARS: int = 40_000
"""Maximum evidence characters included in a single LLM prompt."""