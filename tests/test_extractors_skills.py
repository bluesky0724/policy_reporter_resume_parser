from __future__ import annotations

from resume_parser.extractors import RuleBasedSkillsExtractor, LLMBackedSkillsExtractor
from resume_parser.extractors.llm import StaticLLMClient


def test_rule_based_skills_extractor_extracts_section(sample_resume_text):
    ex = RuleBasedSkillsExtractor()
    skills = ex.extract(sample_resume_text)
    assert "Python" in skills
    assert "FastAPI" in skills
    assert "AWS" in skills
    assert "Docker" in skills
    assert "Machine Learning" in skills


def test_llm_backed_skills_extractor_parses_json_array(sample_resume_text):
    llm = StaticLLMClient(response='["Python", "AWS", "Docker"]')
    ex = LLMBackedSkillsExtractor(llm)
    assert ex.extract(sample_resume_text) == ["Python", "AWS", "Docker"]
