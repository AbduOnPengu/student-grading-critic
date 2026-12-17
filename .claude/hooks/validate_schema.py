#!/usr/bin/env python3
"""Stop hook / validator: parse every grades/*_grade.md into the strict Pydantic
model GraderEvaluation (src/schemas.py) and report violations.

Checks done by the schema: scores within their maximum, total equals the sum of
the criteria, total within 0-10, feedback not empty, and needs_human_review set
whenever total < 5 or flags exist.

Usage:
    py -3 .claude/hooks/validate_schema.py --manual   (run by hand, ignores stdin)
Exit 0 = valid (or pydantic unavailable, skipped with a warning). Exit 2 = invalid.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

try:
    from pydantic import ValidationError
    from schemas import CriterionScore, GraderEvaluation
except ImportError as exc:  # e.g. bare `python` without pydantic
    sys.stderr.write(
        f"SKIPPED schema validation ({exc}). "
        "Install pydantic for this Python: py -3 -m pip install pydantic\n"
    )
    sys.exit(0)

SCORE_RE = re.compile(
    r"^\s*-\s*(?P<name>[^:]+?):\s*(?P<score>\d+(?:\.\d+)?)\s*/\s*(?P<max>\d+(?:\.\d+)?)"
    r"\s*(?:[-\u2013\u2014:]\s*)?(?P<why>.*)$"
)
TOTAL_RE = re.compile(r"^\s*TOTAL:\s*(\d+(?:\.\d+)?)\s*/\s*10\s*$", re.MULTILINE)


def section(text: str, title: str) -> str:
    pattern = rf"^##\s*{re.escape(title)}\s*$(.*?)(?=^##\s|^TOTAL:|\Z)"
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else ""


def parse_grade(path: Path) -> GraderEvaluation:
    text = path.read_text(encoding="utf-8", errors="replace")

    criteria = []
    for line in section(text, "Scores").splitlines():
        m = SCORE_RE.match(line)
        if m:
            criteria.append(
                CriterionScore(
                    criterion=m["name"].strip(),
                    score=float(m["score"]),
                    max_score=float(m["max"]),
                    justification=m["why"].strip(),
                )
            )
    if not criteria:
        raise ValueError(
            "PARSE: no criterion lines found under '## Scores'. Each line must look like "
            "'- Commit Concept: 4/4 - justification'."
        )

    totals = TOTAL_RE.findall(text)
    if len(totals) != 1:
        raise ValueError("PARSE: expected exactly one 'TOTAL: X/10' line.")
    total = float(totals[0])

    raw_flags = section(text, "Flags")
    flags = []
    for part in re.split(r"[\n,;]", raw_flags):
        cleaned = part.strip().lstrip("-").strip()
        if cleaned and cleaned.lower() not in ("none", "none."):
            flags.append(cleaned)

    return GraderEvaluation(
        student_id=path.stem.replace("_grade", ""),
        criteria=criteria,
        total=total,
        feedback=section(text, "Feedback"),
        flags=flags,
        needs_human_review=bool(flags) or total < 5,
    )


def main() -> int:
    if "--manual" not in sys.argv:
        try:
            if not sys.stdin.isatty():
                payload = json.load(sys.stdin)
                if payload.get("stop_hook_active"):
                    return 0  # avoid infinite Stop-hook loops
        except (json.JSONDecodeError, ValueError):
            pass

    grades_dir = ROOT / "grades"
    if not grades_dir.is_dir():
        return 0

    problems = []
    files = sorted(grades_dir.glob("*_grade.md"))
    for path in files:
        try:
            parse_grade(path)
        except ValidationError as exc:
            for err in exc.errors():
                where = ".".join(str(p) for p in err["loc"]) or "grade"
                problems.append(f"{path.name}: VALIDATION {where}: {err['msg']}")
        except ValueError as exc:
            problems.append(f"{path.name}: {exc}")

    if problems:
        sys.stderr.write(
            "SCHEMA VALIDATION FAILED:\n- " + "\n- ".join(problems) + "\n"
            "Fix: edit only the listed grades/<student_id>_grade.md files so criterion "
            "scores stay within their maximum, TOTAL equals their sum, the Feedback "
            "section is not empty, and the Flags section lists any flag. "
            "Then run: py -3 .claude/hooks/validate_schema.py --manual\n"
        )
        return 2

    print(f"OK: {len(files)} grade file(s) match the strict schema.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
