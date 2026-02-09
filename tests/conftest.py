from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Ensure the project root is importable when running tests without an editable install.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture()
def sample_resume_text() -> str:
    return (
        "Adam Ortiz\n"
        "adam.ortiz@example.com | Vancouver, BC\n"
        "Summary: Senior Software Engineer\n"
        "Skills: Python, FastAPI, AWS, Docker, Machine Learning\n"
        "Experience: ...\n"
    )


@pytest.fixture()
def tmp_docx(tmp_path: Path, sample_resume_text: str) -> Path:
    from docx import Document

    p = tmp_path / "resume.docx"
    doc = Document()
    for line in sample_resume_text.splitlines():
        doc.add_paragraph(line)
    doc.save(str(p))
    return p


@pytest.fixture()
def tmp_pdf(tmp_path: Path, sample_resume_text: str) -> Path:
    # Create a small PDF using reportlab so the tests are self-contained.
    from reportlab.pdfgen import canvas

    p = tmp_path / "resume.pdf"
    c = canvas.Canvas(str(p))
    y = 800
    for line in sample_resume_text.splitlines():
        c.drawString(50, y, line)
        y -= 18
    c.save()
    return p
