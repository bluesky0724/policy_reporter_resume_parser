from __future__ import annotations

from resume_parser.extractors import RegexNameExtractor, FallbackExtractor


def test_name_extractor_uses_first_line(sample_resume_text):
    ex = RegexNameExtractor()
    assert ex.extract(sample_resume_text) == "Adam Ortiz"


def test_fallback_extractor_returns_first_non_empty(sample_resume_text):
    class EmptyName(RegexNameExtractor):
        def extract(self, text: str) -> str:
            return ""

    fb = FallbackExtractor([EmptyName(), RegexNameExtractor()])
    assert fb.extract(sample_resume_text) == "Adam Ortiz"
