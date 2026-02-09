from __future__ import annotations

from resume_parser.parsers import PDFParser


def test_pdf_parser_extracts_text(tmp_pdf):
    parser = PDFParser()
    text = parser.parse_to_text(tmp_pdf)
    assert "Adam Ortiz" in text
    assert "adam.ortiz@example.com" in text
