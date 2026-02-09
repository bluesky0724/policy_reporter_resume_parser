from __future__ import annotations

from resume_parser.extractors import RegexEmailExtractor


def test_email_extractor_finds_email(sample_resume_text):
    ex = RegexEmailExtractor()
    assert ex.extract(sample_resume_text) == "adam.ortiz@example.com"


def test_email_extractor_empty_when_missing():
    ex = RegexEmailExtractor()
    assert ex.extract("no email here") == ""
