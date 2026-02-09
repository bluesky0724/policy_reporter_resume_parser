from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class FileParser(ABC):
    """Abstract parser that turns a file into plain text."""

    @abstractmethod
    def parse_to_text(self, file_path: str | Path) -> str:
        raise NotImplementedError
