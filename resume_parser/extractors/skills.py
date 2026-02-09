from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List

from .base import FieldExtractor


_DEFAULT_SKILL_LEXICON = {
    # A small, illustrative lexicon (extend freely).
    "python",
    "java",
    "c#",
    ".net",
    "javascript",
    "typescript",
    "react",
    "angular",
    "vue",
    "node",
    "fastapi",
    "django",
    "flask",
    "sql",
    "postgresql",
    "aws",
    "docker",
    "kubernetes",
    "nlp",
    "machine learning",
    "deep learning",
    "llm",
    "langchain",
    "pandas",
    "spark",
    "airflow",
}


_CANONICAL_SKILL_CASE = {
    "python": "Python",
    "java": "Java",
    "c#": "C#",
    ".net": ".NET",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "node": "Node.js",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "sql": "SQL",
    "postgresql": "PostgreSQL",
    "aws": "AWS",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "nlp": "NLP",
    "llm": "LLM",
    "langchain": "LangChain",
    "pandas": "Pandas",
    "spark": "Spark",
    "airflow": "Airflow",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
}


def _normalize_skill(s: str) -> str:
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    low = s.lower()
    if low in _CANONICAL_SKILL_CASE:
        return _CANONICAL_SKILL_CASE[low]
    # Default: Title Case, but preserve acronyms like "API"
    titled = s.title()
    titled = re.sub(r"\bApi\b", "API", titled)
    return titled


@dataclass(slots=True)
class RuleBasedSkillsExtractor(FieldExtractor[List[str]]):
    """Extract skills by combining:
    - section parsing (Skills: ...),
    - bullet/CSV splitting,
    - lexicon matching for robustness.

    This extractor is intentionally deterministic and test-friendly.
    """

    lexicon: set[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.lexicon is None:
            self.lexicon = set(_DEFAULT_SKILL_LEXICON)

    def extract(self, text: str) -> List[str]:
        text = text or ""
        candidates: list[str] = []

        # 1) Pull explicit "Skills" section lines if present.
        candidates.extend(self._extract_skills_section(text))

        # 2) Lexicon match across the full text (helps when no explicit section).
        candidates.extend(self._lexicon_match(text))

        # Normalize + de-duplicate, preserve original-ish order.
        seen = set()
        out: list[str] = []
        for c in candidates:
            n = _normalize_skill(c)
            key = n.lower()
            if key and key not in seen:
                seen.add(key)
                out.append(n)
        return out

    def _extract_skills_section(self, text: str) -> Iterable[str]:
        # Try to capture content after "Skills" heading.
        # Supports e.g. "SKILLS", "Skills:", "Technical Skills"
        pattern = re.compile(
            r"(?ims)^(?:technical\s+)?skills\s*[:\-]?\s*(.+?)(?:\n\s*\n|\n[A-Z][A-Z\s]{2,}:?$)",
        )
        m = pattern.search(text)
        if not m:
            return []

        block = m.group(1)
        # Split on commas, bullets, pipes, or newlines.
        parts = re.split(r"[\n,\|•·\u2022]+", block)
        return [p.strip(" -\t").strip() for p in parts if p and p.strip()]

    def _lexicon_match(self, text: str) -> Iterable[str]:
        lowered = text.lower()
        found: list[str] = []
        # Sort longer first to avoid partial duplicates (e.g., "machine learning" vs "learning")
        for skill in sorted(self.lexicon, key=len, reverse=True):
            if skill in lowered:
                found.append(skill)
        return found


class LLMBackedSkillsExtractor(FieldExtractor[List[str]]):
    """LLM-based skills extractor.

    This extractor uses an injected LLM client so tests can use a fake client.
    In production, you can wire up Gemini (or another provider) without committing keys.
    """

    def __init__(self, llm_client, *, max_skills: int = 25) -> None:
        self.llm_client = llm_client
        self.max_skills = max_skills

    def extract(self, text: str) -> List[str]:
        prompt = (
            "Extract a JSON array of professional skills from the resume text. "
            "Return only JSON (no markdown), and keep items short (1-4 words). "
            f"Limit to {self.max_skills} items.\n\n"
            "RESUME:\n"
            f"{text[:12000]}"
        )
        raw = self.llm_client.generate(prompt)
        # Be defensive: find first JSON array.
        import json

        start = raw.find("[")
        end = raw.rfind("]")
        if start == -1 or end == -1 or end <= start:
            return []
        try:
            arr = json.loads(raw[start : end + 1])
            if not isinstance(arr, list):
                return []
            out = []
            for item in arr:
                if isinstance(item, str) and item.strip():
                    out.append(item.strip())
            return out[: self.max_skills]
        except Exception:
            return []
