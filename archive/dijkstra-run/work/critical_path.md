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
