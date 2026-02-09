from __future__ import annotations

import re

from .base import FieldExtractor


class RegexEmailExtractor(FieldExtractor[str]):
    """Extract the first email address using a conservative regex."""

    # Fairly strict; avoids trailing punctuation.
    EMAIL_RE = re.compile(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b")

    def extract(self, text: str) -> str:
        match = self.EMAIL_RE.search(text or "")
        return match.group(0) if match else ""
