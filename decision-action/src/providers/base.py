"""Abstract base class for LLM providers."""

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Abstract interface for LLM-based decision evaluation.

    Implementations must provide an evaluate_cases() method that takes
    a prompt and returns the LLM's JSON response as a string.
    """

    @abstractmethod
    def evaluate_cases(self, prompt: str) -> str:
        """Evaluate cases using LLM.

        Args:
            prompt: Full evaluation prompt with cases, evidence, and git context

        Returns:
            JSON string with matched_cases, selected_case, and reason

        Raises:
            RuntimeError: If API call fails or response is invalid
        """
        pass
