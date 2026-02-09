from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Any

from .exceptions import UnsupportedFileTypeError, ConfigurationError
from .models.resume_data import ResumeData
from .parsers import FileParser, PDFParser, WordParser
from .extractors.base import FieldExtractor

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ResumeExtractor:
    """Orchestrates extraction of all fields using field-specific extractors."""

    field_extractors: Mapping[str, FieldExtractor[Any]]

    def extract(self, text: str) -> ResumeData:
        if not self.field_extractors:
            raise ConfigurationError("No field extractors provided.")

        # The assignment specifies exactly these three fields.
        name_ex = self.field_extractors.get("name")
        email_ex = self.field_extractors.get("email")
        skills_ex = self.field_extractors.get("skills")

        if not (name_ex and email_ex and skills_ex):
            missing = [k for k in ("name", "email", "skills") if k not in self.field_extractors]
            raise ConfigurationError(f"Missing required field extractors: {missing}")

        name = str(name_ex.extract(text) or "")
        email = str(email_ex.extract(text) or "")
        skills_val = skills_ex.extract(text) or []
        # Be defensive: normalize to list[str]
        skills = [str(s) for s in skills_val] if isinstance(skills_val, (list, tuple)) else []

        return ResumeData(name=name, email=email, skills=skills)


class ResumeParserFramework:
    """High-level orchestration: select parser by suffix, parse text, then extract fields."""

    def __init__(
        self,
        *,
        resume_extractor: ResumeExtractor,
        parser_registry: Mapping[str, FileParser] | None = None,
    ) -> None:
        self.resume_extractor = resume_extractor
        self.parser_registry = dict(parser_registry or {
            ".pdf": PDFParser(),
            ".docx": WordParser(),
        })

    def parse_resume(self, file_path: str | Path) -> ResumeData:
        path = Path(file_path)
        suffix = path.suffix.lower()
        parser = self.parser_registry.get(suffix)
        if not parser:
            raise UnsupportedFileTypeError(f"No parser registered for file type: {suffix}")

        logger.info("Parsing resume: %s", path.name)
        text = parser.parse_to_text(path)
        if not text.strip():
            logger.warning("Parsed text is empty for: %s", path.name)

        logger.info("Extracting fields for: %s", path.name)
        return self.resume_extractor.extract(text)
