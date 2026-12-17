You are updating my existing workspace folder "student-grading-critic" (Windows). Apply the changes below exactly. Rules:

1. Write content verbatim between the "=== FILE: <path> ===" and "=== END FILE ===" markers. Do not include the marker lines in the files. Do not rewrite or "improve" anything.
2. For files marked (CREATE), create them (make the folder docs/ if missing).
3. For .claude/settings.json (REPLACE), overwrite the whole file with the new content. This is the only file you may overwrite.
4. For files marked (APPEND), add the content to the END of the existing file, leaving everything already there untouched.
5. Do not delete anything. Do not run git commands. Do not modify submissions/, rubric/ or grades/.
6. When finished, run these checks and report the output and exit code of each:
   a. `python .claude/hooks/validate_schema.py --manual`
   b. `py .claude/hooks/validate_schema.py --manual` (if `py` exists)
   c. `python .claude/hooks/check_grade.py` (run it as `"" | python .claude/hooks/check_grade.py` if it hangs)
7. If validate_schema.py reports a PARSE or VALIDATION error on the existing grade files, do NOT edit the grade files. Instead, tell me the exact error and show me the first 15 lines of the failing grade file. Do not change validate_schema.py without telling me.
8. Finally, list every file you created or changed.

=== FILE: docs/architecture.md (CREATE) ===
# Architecture

## Topology (supervisor-worker with an independent checker)

```mermaid
flowchart TD
    H["Human reviewer (HITL)"]
    L["Lead / Orchestrator<br/>DECIDER"]
    R["Researcher<br/>DOER - read-only<br/>tools: Read, Grep, Glob"]
    G["Grader<br/>DOER - writes grades/ only<br/>tools: Read, Grep, Glob, Write, Edit, Bash"]
    K["Hooks (deterministic, Python)<br/>check_grade.py + validate_schema.py"]
    C["Critic<br/>CHECKER - read-only<br/>tools: Read, Grep, Glob, Bash"]
    S[("work/*.md<br/>durable state")]
    P{"Permissions<br/>settings.json"}

    L -->|"brief: Objective, Output format, Tool guidance, Boundaries"| R
    R -->|"distilled report"| L
    L -->|"brief + report"| G
    G -->|"grades/ID_grade.md"| K
    K -->|"exit 0 = valid"| L
    K -->|"exit 2 = fix and retry"| G
    L -->|"brief"| C
    C -->|"PASS / ITERATE + findings"| L
    L -->|"ITERATE with corrections (max 3 turns)"| G
    L -->|"score < 5, plagiarism, empty file, turn limit reached"| H
    H -->|"approves writes to grades/final/"| L
    L <-->|"read plan, write progress and decisions"| S
    P -.->|"enforces least privilege on all agents"| L
```

## Patterns used
- **Orchestrator-Workers**: the Lead decomposes the job and delegates to specialists.
- **Evaluator-Optimizer**: the Critic evaluates the Grader's output and can send it back with corrections.

## Decider / doer / checker separation
| Role | Agent | Can write files? |
|---|---|---|
| Decider | Lead | work/*.md only |
| Doer | Researcher | No |
| Doer | Grader | grades/*_grade.md only |
| Checker | Critic | No |

## Hard enforcement vs soft guidance
- **Soft (can be ignored by a model):** CLAUDE.md, agent instructions.
- **Hard (always enforced):** PreToolUse hook block_rm.py (exit 2), Stop hooks check_grade.py and validate_schema.py (exit 2), permission deny rules in settings.json.

## Context isolation
Each subagent starts in a clean context window, reads only what it needs, and returns a short distilled report. The Lead never holds raw submission text in its own context beyond what it needs for routing.
=== END FILE ===

=== FILE: work/critical_path.md (CREATE) ===
# Critical Path Analysis

## DAG (per student)
Researcher -> Grader -> check_grade.py / validate_schema.py -> Critic

Each step needs the output of the previous one, so inside one student there is no parallelism.

## Measured durations (from the real terminal run, 2026-12-17)
| Step | student_01 | student_02 |
|---|---|---|
| Researcher | ~8 s | ~9 s |
| Grader | ~14 s | ~12 s |
| check_grade.py | < 1 s | < 1 s |
| Critic | ~13 s | not run (HITL stop, score 2/10 < 5) |
| **Agent time on critical path** | **~35 s** | **~21 s** |
| Lead wall-clock for the whole student | ~58 s | ~38 s |

The difference between agent time and wall-clock is Lead overhead (reading state files, writing progress.md and decisions.md).

## Critical path
For one student, every task is on the critical path:
total latency = T(Researcher) + T(Grader) + T(hooks) + T(Critic)
student_01 = 8 + 14 + ~0 + 13 = ~35 s of agent time.

## Slack (float)
- **Within one student:** slack = 0 for every step (strict dependency chain).
- **Across students:** pipelines are independent. If student_01 and student_02 ran in parallel, total time would be the longest pipeline (~35 s) instead of the sum (~56 s). student_02's pipeline would have about 14 s of slack (35 - 21).
- Currently students are processed sequentially. Running them in parallel is the main latency optimization available.

## Optimization opportunities
1. Run independent students in parallel (largest gain).
2. Skip the Critic when the score is below 5 (already done: HITL stop).
3. Keep subagent reports short (under 300 words) so the Lead's context stays small.
=== END FILE ===

=== FILE: .claude/hooks/validate_schema.py (CREATE) ===
#!/usr/bin/env python3
"""Stop hook / validator: parse every grades/*_grade.md into the strict Pydantic
model GraderEvaluation (src/schemas.py) and report violations.

Checks done by the schema: scores within their maximum, total equals the sum of
the criteria, total within 0-10, feedback not empty, and needs_human_review set
whenever total < 5 or flags exist.

Usage:
    python .claude/hooks/validate_schema.py --manual   (run by hand, ignores stdin)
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
        "Install pydantic for this Python: python -m pip install pydantic\n"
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
            "'- Edge Weight Constraints: 4/4 - justification'."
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
            "Then run: python .claude/hooks/validate_schema.py --manual\n"
        )
        return 2

    print(f"OK: {len(files)} grade file(s) match the strict schema.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
=== END FILE ===

=== FILE: .claude/settings.json (REPLACE) ===
{
  "permissions": {
    "allow": [
      "Read(rubric/**)",
      "Read(submissions/**)",
      "Read(work/**)",
      "Read(grades/**)",
      "Edit(work/**)",
      "Edit(grades/*_grade.md)",
      "Bash(python .claude/hooks/check_grade.py)",
      "Bash(python .claude/hooks/validate_schema.py*)"
    ],
    "ask": [
      "Edit(grades/final/**)",
      "Bash(git push:*)"
    ],
    "deny": [
      "Read(.env*)",
      "Read(**/.env*)",
      "Edit(rubric/**)",
      "Edit(submissions/**)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/block_rm.py"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python .claude/hooks/check_grade.py"
          },
          {
            "type": "command",
            "command": "python .claude/hooks/validate_schema.py"
          }
        ]
      }
    ]
  }
}
=== END FILE ===

=== FILE: work/runbook.md (APPEND) ===

## Retry policy
- Retry only **transient** failures (tool timeout, rate limit, network error), maximum 3 attempts.
- Do NOT retry deterministic failures (hook exit 2, permission denied, schema violation). Fix the cause instead.
- Grade writes are **idempotent**: the Grader overwrites grades/<student_id>_grade.md completely, so a retry never creates duplicate or partial grades.
- Hook errors are **instructive**: stderr says what failed and what to do next (see block_rm.py, check_grade.py, validate_schema.py).

## Checkpoint and recovery
- State is saved after every milestone in work/progress.md (status per step per student).
- After a crash or restart: read work/plan.md, work/progress.md and work/decisions.md, then resume from the first step not marked `done`. Never re-run a step already marked `done` or `PASS`.
- A grade file that exists and passes both hooks counts as a completed Grader step.

## Token budget and cost
- One Lead plus three small-context subagents; each subagent reads only the files it needs and returns under 300 words.
- No redundant agent calls: the Critic is skipped when HITL already stops the pipeline (score < 5).
- Process students one at a time (or in parallel; see work/critical_path.md).
- Measured cost of the full run (2 students): fill in from `/cost` or `/status`: ______
=== END FILE ===

=== FILE: work/decisions.md (APPEND) ===
| 9 | Added validate_schema.py (strict Pydantic, Stop hook) | Enforces score maxima, total = sum of criteria, and escalation flags in code instead of by prompt |
| 10 | Schema hook skips with a warning if pydantic is missing | Bare `python` on this machine (MSYS) has no pydantic; avoids blocking the Stop hook |
=== END FILE ===