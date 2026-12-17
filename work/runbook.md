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
py -3 .claude/hooks/check_grade.py --manual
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
