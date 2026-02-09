from __future__ import annotations

from dataclasses import dataclass

from .client import LLMClient


@dataclass(slots=True)
class StaticLLMClient(LLMClient):
    """Test-friendly LLM client that always returns the provided string."""

    response: str

    def generate(self, prompt: str) -> str:  # noqa: ARG002
        return self.response
