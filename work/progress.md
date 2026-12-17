# Progress

| Student | Researcher | Grader | check_grade | Critic | Turns | Status |
|---|---|---|---|---|---|---|
| student_01 | done (projected 9/10, no escalation) | done: grades/student_01_grade.md, TOTAL 9/10 | OK (manual run, exit 0) | PASS (9/10, agrees) | 1 | DONE |
| student_02 | done (1/10) | done: grades/student_02_grade.md, TOTAL 1/10 | OK (manual run, exit 0) | not run (escalated before Critic) | 1 | NEEDS_HUMAN_REVIEW |

## Log
- 2026-12-17: State reset for a recorded demo run. First Git run (9/10 and 1/10) archived in archive/git-run-1/ with its grades and timings.
- 2026-12-17: student_01 re-run reset for the demo recording (previous re-run: 9/10, PASS, archived in archive/git-run-2/).
- 2026-12-17: student_01 graded via DAG: researcher (9/10 projected) -> grader (grades/student_01_grade.md, TOTAL 9/10) -> check_grade.py --manual OK -> critic PASS. Status DONE, turn 1 of 3.
- 2026-12-17: student_02 graded: researcher -> grader (grades/student_02_grade.md, TOTAL 1/10) -> check_grade.py --manual OK. NEEDS_HUMAN_REVIEW: total < 5; commit described as uploading to GitHub (0/4) and push described as "basically the same thing as commit" (0/4). Critic not run, per HITL rule to stop at escalation. Human review needed before any grades/final/ write.
