# Resume Parser Framework — Technical Assignment

This repository implements a small, production-style **pluggable resume parsing framework** that extracts structured data from resume files.

## Output Schema

The framework returns the following JSON shape:

```json
{
  "name": "string",
  "email": "string",
  "skills": ["string"]
}
```

---

## Requirements Coverage (Mapping)

This implementation provides:

- **Abstract file parsing interface** (`FileParser`)
- Concrete parsers:
  - **PDF** parser (`PDFParser`)
  - **Word** parser (`WordParser` for `.docx`)
- **Generic field extractor interface** (`FieldExtractor[T]`)
- Concrete field extractors for:
  - **Name**
  - **Email**
  - **Skills**
- Coordinators:
  - **ResumeExtractor** — orchestrates per-field extractors
  - **ResumeParserFramework** — combines file parsing + extraction and exposes `parse_resume(...)`
- **ML/LLM-based strategy** implemented for at least one field:
  - **ML-based name extractor** via NER (`SpacyNERNameExtractor`, optional dependency)
  - **LLM-based skills extractor** (`LLMBackedSkillsExtractor`, optional dependency via injected client)

---

## Architecture Overview

### High-level flow

1. **Parse file → text**
   - `PDFParser` / `WordParser` produce plain text from an input file.
2. **Extract fields from text**
   - `ResumeExtractor` calls:
     - `name_extractor.extract(text)`
     - `email_extractor.extract(text)`
     - `skills_extractor.extract(text)`
3. **Return structured object**
   - `ResumeData(name, email, skills)` is returned (also convertible to dict/JSON).

### Key design points

- **Pluggability:** Parsers and extractors are wired through registries/dicts (no hard-coded behavior).
- **Extensibility:** Adding new file formats or field strategies requires implementing an interface and registering it.
- **Robustness:** `FallbackExtractor` supports multiple strategies in priority order (e.g., ML first, then heuristic).

---

## Repository Structure

```
resume_parser/
  framework.py              # ResumeExtractor + ResumeParserFramework
  cli.py                    # Command-line entrypoint
  exceptions.py             # Typed errors (parse/extract/config)
  logging_config.py         # Logging configuration used by CLI/apps
  models/
    resume_data.py          # Output schema dataclass
  parsers/
    base.py                 # FileParser interface
    pdf_parser.py           # PDFParser (pdfplumber optional, pypdf fallback)
    word_parser.py          # WordParser (.docx)
  extractors/
    base.py                 # FieldExtractor[T] interface
    composites.py           # FallbackExtractor
    name.py                 # Regex + spaCy NER extractors
    email.py                # Email regex extractor
    skills.py               # Rule-based + LLM-based skills extractors
    llm/
      client.py             # LLMClient interface
      gemini_client.py      # Optional Gemini implementation
      stub_client.py        # Deterministic test stub client
tests/
  ...                       # Unit + integration tests
```

---

## Installation

### Create a virtual environment

**PowerShell (Windows):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Upgrade pip and install dev dependencies:
```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

---

## Running

### CLI: parse and print JSON

```bash
resume-parser parse path/to/resume.pdf
resume-parser parse path/to/resume.docx
```

### CLI: parse and write JSON output

```bash
resume-parser parse path/to/resume.pdf --out out.json
```

Notes:
- `path/to/resume.pdf` is a placeholder. Use either:
  - a **relative path** (relative to your current terminal directory), or
  - an **absolute path**.

---

## Programmatic Usage

```python
from resume_parser.framework import ResumeExtractor, ResumeParserFramework
from resume_parser.extractors import RegexNameExtractor, RegexEmailExtractor, RuleBasedSkillsExtractor

extractors = {
    "name": RegexNameExtractor(),
    "email": RegexEmailExtractor(),
    "skills": RuleBasedSkillsExtractor(),
}

framework = ResumeParserFramework(resume_extractor=ResumeExtractor(extractors))
data = framework.parse_resume("resume.pdf")

print(data.to_dict())
```

---

## ML / LLM Strategies

### ML-based name extraction (spaCy NER)

An ML-based `name` extractor is implemented in `resume_parser/extractors/name.py`:

- `SpacyNERNameExtractor` uses NER to identify `PERSON` entities.
- This extractor is optional to keep the baseline install lightweight.

Enable:
```bash
pip install -e ".[ml]"
python -m spacy download en_core_web_sm
```

Wire it with fallback:

```python
from resume_parser.extractors import SpacyNERNameExtractor, RegexNameExtractor, FallbackExtractor

name_extractor = FallbackExtractor([SpacyNERNameExtractor(), RegexNameExtractor()])
```

### LLM-based skills extraction

`LLMBackedSkillsExtractor` extracts skills via an injected `LLMClient`.

- A deterministic stub client is used in tests (`StaticLLMClient`)
- A provider implementation is included for Gemini (`GeminiClient`) but not required to run the project.

---

## Testing

Run unit + integration tests:

```bash
pytest -q
```

The test suite includes:
- Parser tests for `.pdf` and `.docx`
- Extractor tests for name/email/skills
- End-to-end framework tests

---

## Logging & Error Handling

- The framework uses typed exceptions:
  - `ParseError`, `ExtractionError`, `UnsupportedFileTypeError`, `ConfigurationError`
- The CLI configures structured logging via `resume_parser/logging_config.py`

To increase verbosity:
```bash
resume-parser --log-level DEBUG parse path/to/resume.pdf
```

---

## CI

A GitHub Actions workflow runs:
- `ruff` (lint)
- `pytest` (tests)
across multiple Python versions.

---

## Extending the Framework

### Add a new file format

1. Implement `FileParser.parse_to_text(file_path)`
2. Register the parser with a suffix:

```python
framework = ResumeParserFramework(
    resume_extractor=extractor,
    parser_registry={".pdf": PDFParser(), ".docx": WordParser(), ".txt": MyTxtParser()},
)
```

### Add a new field extraction strategy

1. Implement `FieldExtractor[T]`
2. Swap it into the extractor map:

```python
extractors["skills"] = MyNewSkillsExtractor()
```

---

## Notes / Limitations

- Resume formats vary widely; this assignment focuses on **framework design, extensibility, and testability**.
- PDF text extraction quality depends on how the PDF was generated (text-based vs image-based). OCR is not included by default.
