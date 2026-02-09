from __future__ import annotations

import argparse
import json
from pathlib import Path

from .framework import ResumeExtractor, ResumeParserFramework
from .logging_config import configure_logging
from .extractors import RegexEmailExtractor, RegexNameExtractor, RuleBasedSkillsExtractor, FallbackExtractor


def build_default_framework() -> ResumeParserFramework:
    # Example default wiring: name uses fallback (regex then empty), email regex, skills rule-based.
    name_extractor = FallbackExtractor([RegexNameExtractor()])
    extractors = {
        "name": name_extractor,
        "email": RegexEmailExtractor(),
        "skills": RuleBasedSkillsExtractor(),
    }
    return ResumeParserFramework(resume_extractor=ResumeExtractor(extractors))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="resume-parser", description="Pluggable resume parsing framework")
    parser.add_argument("--log-level", default=None, help="Set LOG_LEVEL (INFO, DEBUG, etc.)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_parse = sub.add_parser("parse", help="Parse a resume file and print JSON.")
    p_parse.add_argument("file", help="Path to resume (.pdf or .docx)")
    p_parse.add_argument("--out", default=None, help="Write JSON to this file instead of stdout")

    args = parser.parse_args(argv)
    configure_logging(args.log_level)

    if args.cmd == "parse":
        fw = build_default_framework()
        data = fw.parse_resume(args.file)
        payload = json.dumps(data.to_dict(), indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).write_text(payload, encoding="utf-8")
        else:
            print(payload)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
