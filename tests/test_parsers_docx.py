from __future__ import annotations

from resume_parser.parsers import WordParser


def test_word_parser_extracts_text(tmp_docx):
    parser = WordParser()
    text = parser.parse_to_text(tmp_docx)
    assert "Adam Ortiz" in text
    assert "adam.ortiz@example.com" in text
