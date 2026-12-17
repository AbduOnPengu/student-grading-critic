#!/usr/bin/env python3
"""Stop hook / validator: every grades/*.md must contain 'TOTAL: X/10' with 0 <= X <= 10.

Exit 0 = valid. Exit 2 = invalid; stderr tells Claude how to fix it.
Usage by hand: py -3 .claude/hooks/check_grade.py --manual
"""
import json
import re
import sys
from pathlib import Path

TOTAL_RE = re.compile(r"^\s*TOTAL:\s*(\d+(?:\.\d+)?)\s*/\s*10\s*$", re.MULTILINE)


def main() -> int:
    # As a Stop hook, Claude Code sends JSON on stdin. Run by hand, use
    # --manual so the script never waits on an open, empty stdin (it used to hang).
    if "--manual" not in sys.argv:
        try:
            if not sys.stdin.isatty():
                payload = json.load(sys.stdin)
                # Avoid infinite Stop-hook loops.
                if payload.get("stop_hook_active"):
                    return 0
        except (json.JSONDecodeError, ValueError):
            pass

    root = Path.cwd()
    grades_dir = root / "grades"
    if not grades_dir.is_dir():
        return 0  # Nothing graded yet.

    problems = []
    for path in sorted(grades_dir.glob("*.md")):  # top-level grade files
        text = path.read_text(encoding="utf-8", errors="replace")
        matches = TOTAL_RE.findall(text)
        if not matches:
            problems.append(f"{path.name}: missing a line exactly like 'TOTAL: X/10'.")
        elif len(matches) > 1:
            problems.append(f"{path.name}: multiple TOTAL lines found; keep exactly one.")
        else:
            value = float(matches[0])
            if not 0 <= value <= 10:
                problems.append(f"{path.name}: TOTAL {value} is outside 0-10.")

    if problems:
        sys.stderr.write(
            "GRADE VALIDATION FAILED:\n- " + "\n- ".join(problems) + "\n"
            "Fix: rewrite each listed grades/<student_id>_grade.md so it ends with "
            "a single line 'TOTAL: X/10' where X is the sum of criterion scores "
            "(0-10), then run: py -3 .claude/hooks/check_grade.py --manual\n"
        )
        return 2
    print(f"OK: {len(list(grades_dir.glob('*.md')))} grade file(s) valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
