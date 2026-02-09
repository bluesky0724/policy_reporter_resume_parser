from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class FieldExtractor(ABC, Generic[T]):
    """Extract a specific field from plain text."""

    @abstractmethod
    def extract(self, text: str) -> T:
        raise NotImplementedError
