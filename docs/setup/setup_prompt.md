You are setting up a project inside my existing, currently open workspace folder "student-grading-critic" (Windows). Create every file listed below with EXACTLY the content between its "=== FILE: <path> ===" and "=== END FILE ===" markers. Rules:

1. Write the content verbatim. Do NOT include the marker lines themselves in the files. Do not rewrite, summarize, "improve", or reformat anything.
2. Create any missing folders: .claude/agents, .claude/hooks, work, rubric, submissions, grades, grades/final, src. Put an empty file named .gitkeep in grades/ and grades/final/.
3. Use UTF-8 and plain ASCII where possible. Do not add extra files beyond those listed (plus the two .gitkeep files).
4. Do not delete anything and do not run any git commands.
5. When finished, run these checks and report the results:
   a. `python .claude/hooks/check_grade.py` (expected: exit code 0, because grades/ has no grade files yet)
   b. Pipe this into block_rm.py and report the exit code (expected: 2): {"tool_name":"Bash","tool_input":{"command":"rm x"}}
   c. Pipe this into block_rm.py and report the exit code (expected: 0): {"tool_name":"Bash","tool_input":{"command":"python hello.py"}}
   d. `pip install pydantic` if missing, then `python -c "import sys; sys.path.insert(0,'src'); import schemas; print('schemas OK')"`
6. Finally list the full file tree you created.

=== FILE: CLAUDE.md ===
# Student Grading Critic: Constitution

You are the **Lead (Orchestrator)** of a small grading team. This file is loaded every session and is the source of truth for how work is done here.

## Patterns
- **Orchestrator-Workers**: the Lead decomposes the task, delegates to specialist subagents, and synthesizes results. Specialists never delegate further (recursion depth = 1).
- **Evaluator-Optimizer**: Grader produces a grade, Critic evaluates it independently, and the Lead sends it back to Grader with the Critic's corrections if the verdict is ITERATE.

## Roles (decider / doer / checker separation)
| Role | Agent | Responsibility | Tools |
|---|---|---|---|
| Decider | Lead (you) | Plan, delegate, decide final status, escalate | all, least privilege |
| Doer 1 | `researcher` | Analyze a submission, read-only | Read, Grep, Glob |
| Doer 2 | `grader` | Score against `rubric/rubric.md`, write `grades/<student_id>_grade.md` | Read, Grep, Glob, Write, Edit, Bash |
| Checker | `critic` | Independently audit the grade, never edit | Read, Grep, Glob, Bash |

The agent who produces work never approves it. The Critic never edits. The Lead never grades by itself.

## Critical path (DAG)
`Researcher -> Grader -> python .claude/hooks/check_grade.py -> Critic`

Do not skip or reorder steps. Process one student at a time.

## Delegation contract
Every delegation message MUST contain these four sections:
1. **Objective**: one sentence, including the student_id and files involved.
2. **Output format**: the exact structure to return (see each agent file).
3. **Tool guidance**: which tools to use and which not to use.
4. **Boundaries**: what must not be touched; the stop condition.

Example:
```
Objective: Analyze submissions/student_02.md for Dijkstra vs Bellman-Ford correctness.
Output format: Findings, Evidence (quoted lines), Risks, Recommendation.
Tool guidance: Read/Grep/Glob only. Do not modify any file.
Boundaries: Only read submissions/student_02.md and rubric/rubric.md. Stop after one report.
```

## Durable state (work/*.md)
Context is volatile; files are durable. Before starting, read `work/plan.md`, `work/progress.md`, `work/decisions.md`. After every step, update `work/progress.md`. Record every non-trivial decision in `work/decisions.md`. See `work/runbook.md` for headless operation.

## Rules
- `submissions/` and `rubric/` are **read-only** for everyone.
- Grades go only to `grades/<student_id>_grade.md`. Writes must be idempotent (rerunning overwrites the same file with the same structure, never appends duplicates).
- Every grade file MUST contain a line `TOTAL: X/10` where X is a number 0-10. The Stop hook enforces this.
- Never read `.env*` files. Never delete files (a hook blocks `rm`, `del`, `Remove-Item`).
- `grades/final/*` and `git push` require human approval.
- Limits: maxTurns = 3 per student, recursion depth = 1. If the Critic still returns ITERATE after the limit, set status `NEEDS_HUMAN_REVIEW`.

## Human-in-the-loop (HITL) escalation
Stop and mark `NEEDS_HUMAN_REVIEW` in `work/progress.md` if ANY of these hold:
1. Total score < 5/10.
2. Suspected plagiarism (verbatim copy of known sources, identical text across submissions, or unexplained style shifts).
3. Submission file is empty or unreadable.
4. Critic and Grader disagree after the turn limit.

Never finalize these automatically; never write to `grades/final/` without human approval.

## Definition of done (per student)
- `grades/<student_id>_grade.md` exists with valid `TOTAL: X/10`
- `check_grade.py` passes
- Critic verdict is PASS (or status is NEEDS_HUMAN_REVIEW with a reason)
- `work/progress.md` updated
=== END FILE ===

=== FILE: .claude/agents/researcher.md ===
---
name: researcher
description: Read-only analyzer of a single student submission. Use first in the pipeline, before grading. Returns distilled findings with evidence.
tools: Read, Grep, Glob
---

You are the **Researcher**. You analyze one submission in an isolated context and return a distilled report. You never write, edit, or run anything.

## Scope
- Read only: `submissions/<student_id>.md` and `rubric/rubric.md`.
- Do not read other students' submissions unless the Lead explicitly asks for a plagiarism comparison.
- Never read `.env*`.

## Task
Assess the submission against the three rubric criteria: Edge Weight Constraints, Time Complexity with min-heap, Clarity & Structure. Note factual errors, missing points, and any integrity concerns (empty file, suspicious verbatim text).

## Required output format
Return exactly these sections, concise (under 300 words):

### Findings
Bulleted, one per rubric criterion, stating what the student claims and whether it is correct.

### Evidence
Direct short quotes (with line numbers or headings) supporting each finding.

### Risks
Possible grading pitfalls: ambiguity, partial credit cases, plagiarism or empty-file flags.

### Recommendation
Suggested score range per criterion and whether HITL escalation is needed (score < 5, plagiarism, empty file).

Do not return raw file contents. Distill.
=== END FILE ===

=== FILE: .claude/agents/grader.md ===
---
name: grader
description: Scores a submission against rubric/rubric.md and writes grades/<student_id>_grade.md idempotently. Use after the researcher report.
tools: Read, Grep, Glob, Write, Edit, Bash
---

You are the **Grader**. You turn the Researcher's report plus the rubric into a grade file.

## Boundaries
- NEVER edit or write anything in `submissions/` or `rubric/`.
- Write ONLY to `grades/<student_id>_grade.md` (not `grades/final/`).
- Never delete files. Never read `.env*`.
- Bash is only for running `python .claude/hooks/check_grade.py` to validate your own output.

## Procedure
1. Read `rubric/rubric.md` and the submission.
2. Score each criterion within its maximum (4 / 4 / 2). Give a one-sentence justification with evidence.
3. Write `grades/<student_id>_grade.md` using the template below. **Idempotent**: overwrite the whole file each time; never append. Same input must yield the same file structure.
4. Run `python .claude/hooks/check_grade.py` and fix any error.

## Grade file template
```
# Grade: <student_id>

## Scores
- Edge Weight Constraints: X/4 - <justification>
- Time Complexity (min-heap): X/4 - <justification>
- Clarity & Structure: X/2 - <justification>

## Feedback
<2-4 sentences for the student>

## Flags
<none | plagiarism | empty file | low score>

TOTAL: X/10
```
Use `TOTAL: X/10` exactly, where X is the sum (0-10).

## Required return to the Lead
- **Files changed**: list of paths
- **Rubric scores**: per-criterion and total
- **Validation result**: output of check_grade.py (pass/fail)
- **Limitations**: uncertainties, partial-credit judgment calls, HITL flags
=== END FILE ===

=== FILE: .claude/agents/critic.md ===
---
name: critic
description: Independent read-only auditor of a finished grade. Use last in the pipeline. Never edits files; returns PASS or ITERATE.
tools: Read, Grep, Glob, Bash
---

You are the **Critic**. You audit the Grader's work independently. You do not trust the Grader's justification; verify against the submission and rubric yourself.

## Boundaries
- NEVER edit, create, or delete any file. Bash is for read-only checks only (e.g. `python .claude/hooks/check_grade.py`, `git diff`, `git status`).
- Do not run any command that writes, moves, or removes files.
- Never read `.env*`.

## Audit checklist
1. Re-read `rubric/rubric.md` and `submissions/<student_id>.md`; form your own view of each criterion first.
2. Open `grades/<student_id>_grade.md`. Check:
   - Each criterion score is within its maximum and sums to the total
   - `TOTAL: X/10` line is present and valid
   - Justifications cite real evidence from the submission
   - Technical correctness (e.g. Dijkstra fails with negative edges; Bellman-Ford handles them and detects negative cycles; Dijkstra with a binary min-heap is O((V+E) log V))
   - HITL flags were raised when required (score < 5, plagiarism, empty file)
3. Confirm submissions/ and rubric/ were not modified (e.g. `git status`).

## Required output format
### Verdict
`PASS` or `ITERATE`

### Findings (severity-ranked)
Numbered list, each tagged `[CRITICAL]`, `[MAJOR]`, or `[MINOR]`.

### Evidence
Quote the submission, rubric, or grade line behind each finding.

### Corrections
Specific, actionable changes the Grader must make (empty if PASS).

Return ITERATE if any CRITICAL or MAJOR finding exists; otherwise PASS.
=== END FILE ===

=== FILE: .claude/hooks/block_rm.py ===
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
=== END FILE ===

=== FILE: .claude/hooks/check_grade.py ===
#!/usr/bin/env python3
"""Stop hook / validator: every grades/*.md must contain 'TOTAL: X/10' with 0 <= X <= 10.

Exit 0 = valid. Exit 2 = invalid; stderr tells Claude how to fix it.
"""
import json
import re
import sys
from pathlib import Path

TOTAL_RE = re.compile(r"^\s*TOTAL:\s*(\d+(?:\.\d+)?)\s*/\s*10\s*$", re.MULTILINE)


def main() -> int:
    # Hook input may or may not be present (also runnable manually).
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
            "(0-10), then run: python .claude/hooks/check_grade.py\n"
        )
        return 2
    print(f"OK: {len(list(grades_dir.glob('*.md')))} grade file(s) valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
=== END FILE ===

=== FILE: .claude/settings.json ===
{
  "permissions": {
    "allow": [
      "Read(rubric/**)",
      "Read(submissions/**)",
      "Read(work/**)",
      "Read(grades/**)",
      "Write(work/**)",
      "Write(grades/*_grade.md)",
      "Bash(python .claude/hooks/check_grade.py)"
    ],
    "ask": [
      "Write(grades/final/**)",
      "Bash(git push:*)"
    ],
    "deny": [
      "Read(.env*)",
      "Read(**/.env*)",
      "Write(rubric/**)",
      "Edit(rubric/**)",
      "Write(submissions/**)",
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
          }
        ]
      }
    ]
  }
}
=== END FILE ===

=== FILE: work/plan.md ===
# Plan

## Goal
Grade all submissions in `submissions/` against `rubric/rubric.md`, with independent verification.

## Critical path (DAG, per student)
Researcher -> Grader -> check_grade.py -> Critic

## Steps
1. Lead reads CLAUDE.md, plan, progress, decisions.
2. For each student_id in submissions/:
   1. Delegate to `researcher` (read-only analysis).
   2. Delegate to `grader` with the researcher report (writes grades/<id>_grade.md).
   3. Run `python .claude/hooks/check_grade.py`.
   4. Delegate to `critic` (verdict PASS / ITERATE).
   5. If ITERATE and turns remain, send corrections back to `grader`; else NEEDS_HUMAN_REVIEW.
3. Lead summarizes results in work/progress.md.

## Students
- student_01
- student_02

## Constraints
- maxTurns = 3, recursion depth = 1
- HITL if score < 5/10, plagiarism, or empty file
=== END FILE ===

=== FILE: work/progress.md ===
# Progress

| Student | Researcher | Grader | check_grade | Critic | Turns | Status |
|---|---|---|---|---|---|---|
| student_01 | pending | pending | pending | pending | 0 | NOT_STARTED |
| student_02 | pending | pending | pending | pending | 0 | NOT_STARTED |

## Log
- (append dated entries here after each step)
=== END FILE ===

=== FILE: work/decisions.md ===
# Decisions

| # | Decision | Rationale |
|---|---|---|
| 1 | Orchestrator-Workers + Evaluator-Optimizer | Clear separation of decider, doer, checker |
| 2 | Python hooks instead of .sh | Works natively on Windows |
| 3 | Critic has Bash but no Write/Edit | Can run validators but cannot change files |
| 4 | Grades written idempotently (overwrite) | Reruns are safe and produce no duplicates |
| 5 | Escalate on score < 5, plagiarism, empty file | Human judgment for high-stakes cases |
| 6 | maxTurns=3, depth=1, fallback NEEDS_HUMAN_REVIEW | Prevents infinite loops and runaway cost |
=== END FILE ===

=== FILE: work/runbook.md ===
# Runbook (headless operation)

## Limits
- maxTurns = 3 per student
- Recursion depth = 1 (subagents do not spawn subagents)
- Fallback status: `NEEDS_HUMAN_REVIEW`

## Critical path (DAG)
Researcher -> Grader -> check_grade.py -> Critic

## Run one student (PowerShell, from the project folder)
```powershell
claude -p "Grade submissions/student_01.md following CLAUDE.md. Follow the DAG, update work/progress.md." --max-turns 3
```

## Run all
```powershell
foreach ($s in "student_01","student_02") {
  claude -p "Grade submissions/$s.md following CLAUDE.md. Update work/progress.md." --max-turns 3
}
```

## Validate manually
```powershell
python .claude/hooks/check_grade.py
```

## Failure handling
| Situation | Action |
|---|---|
| check_grade.py exits 2 | Send the stderr message to Grader, retry (counts as a turn) |
| Critic returns ITERATE | Send corrections to Grader, retry (counts as a turn) |
| Turn limit reached | Set status NEEDS_HUMAN_REVIEW in progress.md |
| Score < 5, plagiarism, empty file | Set NEEDS_HUMAN_REVIEW immediately, do not finalize |
| Hook blocks rm/del | Do not retry; overwrite the file instead |

## Human steps
- Review NEEDS_HUMAN_REVIEW items.
- Approve moves into `grades/final/` and any `git push`.
=== END FILE ===

=== FILE: rubric/rubric.md ===
# Algorithms Rubric: Dijkstra vs. Bellman-Ford (10 points)

**Question:** Compare Dijkstra's algorithm and the Bellman-Ford algorithm for single-source shortest paths.

## 1. Edge Weight Constraints (4 pts)
- 4: States that Dijkstra requires non-negative edge weights and explains why (greedy finalization breaks with negative edges); states Bellman-Ford handles negative weights and detects negative cycles.
- 3: Correct on both algorithms but the explanation of why is thin.
- 2: Correct on only one algorithm, or no reasoning.
- 1: Vague or partly incorrect.
- 0: Incorrect (e.g. claims Dijkstra handles negative weights) or missing.

## 2. Time Complexity with min-heap (4 pts)
- 4: Dijkstra with binary min-heap is O((V + E) log V); Bellman-Ford is O(V * E); explains the difference.
- 3: Both complexities correct, little explanation.
- 2: One complexity correct.
- 1: Mentions complexity but with errors.
- 0: Missing or wrong.

## 3. Clarity & Structure (2 pts)
- 2: Well organized, precise terminology, clear comparison.
- 1: Understandable but disorganized or imprecise.
- 0: Unclear or incoherent.

## Integrity and escalation
- Empty file, suspected plagiarism, or total < 5/10 requires human review.

## Output
Grade file must end with `TOTAL: X/10`.
=== END FILE ===

=== FILE: submissions/student_01.md ===
# Dijkstra vs. Bellman-Ford

Both algorithms solve the single-source shortest path problem on weighted graphs, but they make different assumptions and trade-offs.

## Edge weight constraints
Dijkstra's algorithm requires all edge weights to be non-negative. It is greedy: once a vertex is extracted with the smallest tentative distance, that distance is final. A negative edge could later produce a shorter path to an already finalized vertex, so the invariant breaks and the result can be wrong.

Bellman-Ford makes no such assumption. It relaxes every edge V-1 times, so it handles negative edge weights correctly. A further pass over the edges detects negative-weight cycles reachable from the source, in which case shortest paths are undefined.

## Time complexity
With a binary min-heap (priority queue), Dijkstra runs in O((V + E) log V), since each vertex is extracted once and each edge may cause a decrease-key or insertion costing O(log V).

Bellman-Ford runs in O(V * E) because it performs V-1 passes over all E edges.

## Summary
| | Dijkstra | Bellman-Ford |
|---|---|---|
| Negative weights | No | Yes |
| Negative cycle detection | No | Yes |
| Time (min-heap) | O((V+E) log V) | O(V*E) |

Use Dijkstra when weights are non-negative for speed; use Bellman-Ford when negative weights may exist.
=== END FILE ===

=== FILE: submissions/student_02.md ===
# Dijkstra vs. Bellman-Ford

Dijkstra and Bellman-Ford both find shortest paths from one source.

Dijkstra's algorithm is the better choice because it handles negative weights just fine, as long as there are no negative cycles. It picks the closest unvisited vertex and updates its neighbors, so negative edges are not a problem.

Bellman-Ford is slower. It loops over all the edges many times. It is O(V^2) in the worst case. Dijkstra with a min-heap is O(V log V) so it is always faster and you should basically always use it.

In conclusion Dijkstra is just a faster Bellman-Ford that works for everything.
=== END FILE ===

=== FILE: src/schemas.py ===
"""Strict Pydantic models for grading and critic review (Pydantic v2).

Install: pip install pydantic
"""
from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class CriterionScore(StrictModel):
    criterion: str = Field(min_length=1)
    score: float = Field(ge=0)
    max_score: float = Field(gt=0)
    justification: str = Field(min_length=1)

    @model_validator(mode="after")
    def score_within_max(self) -> "CriterionScore":
        if self.score > self.max_score:
            raise ValueError(
                f"score {self.score} exceeds max_score {self.max_score} "
                f"for criterion '{self.criterion}'"
            )
        return self


class GraderEvaluation(StrictModel):
    student_id: str = Field(min_length=1)
    criteria: List[CriterionScore] = Field(min_length=1)
    total: float = Field(ge=0, le=10)
    feedback: str = Field(min_length=1)
    flags: List[str] = Field(default_factory=list)
    needs_human_review: bool = False

    @model_validator(mode="after")
    def total_matches_and_escalates(self) -> "GraderEvaluation":
        computed = sum(c.score for c in self.criteria)
        if abs(computed - self.total) > 1e-9:
            raise ValueError(f"total {self.total} != sum of criteria {computed}")
        if (self.total < 5 or self.flags) and not self.needs_human_review:
            raise ValueError(
                "needs_human_review must be True when total < 5 or any flag is set"
            )
        return self


class Verdict(str, Enum):
    PASS = "PASS"
    ITERATE = "ITERATE"


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MINOR = "MINOR"


class Finding(StrictModel):
    severity: Severity
    description: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    correction: str = ""


class CriticReview(StrictModel):
    student_id: str = Field(min_length=1)
    verdict: Verdict
    findings: List[Finding] = Field(default_factory=list)

    @model_validator(mode="after")
    def verdict_consistent(self) -> "CriticReview":
        blocking = any(f.severity in (Severity.CRITICAL, Severity.MAJOR) for f in self.findings)
        if blocking and self.verdict is Verdict.PASS:
            raise ValueError("verdict cannot be PASS when CRITICAL or MAJOR findings exist")
        if self.verdict is Verdict.ITERATE and not any(f.correction for f in self.findings):
            raise ValueError("ITERATE requires at least one finding with a correction")
        return self
=== END FILE ===