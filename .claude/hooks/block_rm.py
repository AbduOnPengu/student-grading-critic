#!/usr/bin/env python3
"""PreToolUse hook: block destructive delete commands (rm, del, Remove-Item).

Reads the hook JSON from stdin. Exit code 2 blocks the tool call and
feeds stderr back to Claude.
"""
import json
import re
import sys

# Matches rm / del / erase / rmdir / rd / Remove-Item as a command word.
DANGEROUS = re.compile(
    r"(?:^|[\s;&|(`])(?:rm|del|erase|rmdir|rd|remove-item|ri)(?=$|[\s;&|)`])",
    re.IGNORECASE,
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # Malformed input: do not block unrelated activity.

    if payload.get("tool_name") != "Bash":
        return 0

    command = (payload.get("tool_input") or {}).get("command", "")
    if DANGEROUS.search(command):
        sys.stderr.write(
            "BLOCKED: deleting files is not allowed in this project "
            "(rm / del / Remove-Item).\n"
            "Grades are written idempotently, so overwrite "
            "grades/<student_id>_grade.md instead of deleting it.\n"
            "If a deletion is truly needed, ask the human to do it manually "
            "and mark the task NEEDS_HUMAN_REVIEW.\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
