from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Generic, TypeVar, Sequence, Any

from ..exceptions import ExtractionError
from .base import FieldExtractor

logger = logging.getLogger(__name__)

T = TypeVar("T")


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if value == "":
        return True
    if isinstance(value, (list, tuple, set, dict)) and len(value) == 0:
        return True
    return False


@dataclass(slots=True)
class FallbackExtractor(FieldExtractor[T], Generic[T]):
    """Try a sequence of extractors in order and return the first non-empty value.

    This enables pluggable strategies without changing the calling code.
    """

    extractors: Sequence[FieldExtractor[T]]

    def extract(self, text: str) -> T:
        last_error: Exception | None = None

        for extractor in self.extractors:
            try:
                value = extractor.extract(text)
                if not _is_empty(value):
                    return value
            except Exception as e:  # noqa: BLE001
                last_error = e
                logger.debug("Extractor %s failed, trying next: %s", extractor.__class__.__name__, e)
                continue

        if last_error:
            raise ExtractionError(f"All fallback extractors failed. Last error: {last_error}") from last_error
        raise ExtractionError("All fallback extractors returned empty values.")
