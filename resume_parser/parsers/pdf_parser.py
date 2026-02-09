from __future__ import annotations

import logging
from pathlib import Path

from ..exceptions import ParseError
from .base import FileParser

logger = logging.getLogger(__name__)


class PDFParser(FileParser):
    """Parse a PDF file into text.

    Strategy:
    1) Try `pdfplumber` if installed (better layout extraction).
    2) Fall back to `pypdf` (small dependency footprint).
    """

    def parse_to_text(self, file_path: str | Path) -> str:
        path = Path(file_path)
        if not path.exists():
            raise ParseError(f"PDF file does not exist: {path}")

        # 1) pdfplumber (optional)
        try:
            import pdfplumber  # type: ignore

            text_parts: list[str] = []
            with pdfplumber.open(str(path)) as pdf:
                for page in pdf.pages:
                    text_parts.append(page.extract_text() or "")
            text = "\n".join(text_parts).strip()
            if text:
                return text
            logger.warning("pdfplumber extracted empty text for %s; falling back to pypdf", path)
        except ModuleNotFoundError:
            logger.debug("pdfplumber not installed; using pypdf for %s", path)
        except Exception as e:
            logger.warning("pdfplumber failed for %s: %s; falling back to pypdf", path, e)

        # 2) pypdf fallback
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(str(path))
            text = "\n".join([(p.extract_text() or "") for p in reader.pages]).strip()
            return text
        except Exception as e:
            raise ParseError(f"Failed to parse PDF: {path}. Error: {e}") from e
