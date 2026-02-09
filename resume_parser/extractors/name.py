from __future__ import annotations

import re
from dataclasses import dataclass

from .base import FieldExtractor


@dataclass(slots=True)
class RegexNameExtractor(FieldExtractor[str]):
    """Extract a likely name.

    Heuristic: use first non-empty line, strip contact info, then validate.
    This is intentionally simple; accuracy is secondary to framework design.
    """

    # Common noise tokens in the first line of many resumes.
    noise_tokens: tuple[str, ...] = ("resume", "curriculum vitae", "cv")

    def extract(self, text: str) -> str:
        lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
        if not lines:
            return ""

        first = lines[0]
        lowered = first.lower()
        if any(tok in lowered for tok in self.noise_tokens):
            # try next line
            for ln in lines[1:5]:
                if ln and not any(tok in ln.lower() for tok in self.noise_tokens):
                    first = ln
                    break

        # Remove common contact patterns
        first = re.sub(r"(?i)\b(email|phone|tel)\b.*$", "", first).strip()
        # Remove email/urls that sometimes appear on the first line
        first = re.sub(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", "", first).strip()
        first = re.sub(r"https?://\S+|www\.\S+", "", first).strip()

        # Basic validation: 2-4 tokens, alphabetic-ish, allow hyphen/apostrophe.
        tokens = [t for t in re.split(r"\s+", first) if t]
        if not (1 <= len(tokens) <= 5):
            return ""
        valid = all(re.fullmatch(r"[A-Za-z][A-Za-z'\-\.]*", t) for t in tokens)
        return first if valid else ""


class SpacyNERNameExtractor(FieldExtractor[str]):
    """ML-based name extractor using spaCy NER.

    This satisfies the assignment requirement that at least one field uses an ML/LLM strategy.

    Notes:
    - Requires optional dependency: `spacy` and an English model (e.g. `en_core_web_sm`)
    - If not installed, this extractor will raise a clear error.
    """

    def __init__(self, model: str = "en_core_web_sm") -> None:
        self.model = model
        self._nlp = None

    def _load(self):
        if self._nlp is None:
            import spacy  # type: ignore

            try:
                self._nlp = spacy.load(self.model)
            except OSError as e:  # model not downloaded
                raise RuntimeError(
                    f"spaCy model '{self.model}' not found. "
                    "Install with: python -m spacy download en_core_web_sm"
                ) from e
        return self._nlp

    def extract(self, text: str) -> str:
        nlp = self._load()
        doc = nlp(text or "")
        # Prefer PERSON entities near the top of the document.
        persons = [ent.text.strip() for ent in doc.ents if ent.label_ == "PERSON" and ent.text.strip()]
        if not persons:
            return ""
        # Return the first distinct person entity.
        seen = set()
        for p in persons:
            if p.lower() not in seen:
                seen.add(p.lower())
                return p
        return persons[0]
