from __future__ import annotations

import pytest

from resume_parser.framework import ResumeExtractor, ResumeParserFramework
from resume_parser.extractors import RegexEmailExtractor, RegexNameExtractor, RuleBasedSkillsExtractor
from resume_parser.exceptions import UnsupportedFileTypeError, ConfigurationError


def test_framework_parses_pdf_end_to_end(tmp_pdf):
    extractor = ResumeExtractor(
        {
            "name": RegexNameExtractor(),
            "email": RegexEmailExtractor(),
            "skills": RuleBasedSkillsExtractor(),
        }
    )
    fw = ResumeParserFramework(resume_extractor=extractor)
    data = fw.parse_resume(tmp_pdf)
    assert data.name == "Adam Ortiz"
    assert data.email == "adam.ortiz@example.com"
    assert "Python" in data.skills


def test_framework_unsupported_suffix(tmp_path):
    f = tmp_path / "resume.txt"
    f.write_text("hello", encoding="utf-8")

    extractor = ResumeExtractor(
        {
            "name": RegexNameExtractor(),
            "email": RegexEmailExtractor(),
            "skills": RuleBasedSkillsExtractor(),
        }
    )
    fw = ResumeParserFramework(resume_extractor=extractor)
    with pytest.raises(UnsupportedFileTypeError):
        fw.parse_resume(f)


def test_resume_extractor_missing_field_raises(sample_resume_text):
    extractor = ResumeExtractor({"name": RegexNameExtractor()})
    with pytest.raises(ConfigurationError):
        extractor.extract(sample_resume_text)
