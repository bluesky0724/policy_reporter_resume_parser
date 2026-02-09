from __future__ import annotations

from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Small interface to abstract any LLM provider."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        raise NotImplementedError
