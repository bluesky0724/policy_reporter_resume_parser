from __future__ import annotations

from pathlib import Path

from docx import Document  # python-docx

from ..exceptions import ParseError
from .base import FileParser


class WordParser(FileParser):
    """Parse a .docx Word document into text."""

    def parse_to_text(self, file_path: str | Path) -> str:
        path = Path(file_path)
        if not path.exists():
            raise ParseError(f"Word file does not exist: {path}")
        if path.suffix.lower() != ".docx":
            raise ParseError(f"WordParser only supports .docx, got: {path.suffix}")

        try:
            doc = Document(str(path))
            paras = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
            # Also include table text if present
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        cell_text = (cell.text or "").strip()
                        if cell_text:
                            paras.append(cell_text)
            return "\n".join(paras).strip()
        except Exception as e:
            raise ParseError(f"Failed to parse DOCX: {path}. Error: {e}") from e
