# Critical Path Analysis

## DAG (per student)
Researcher -> Grader -> check_grade.py / validate_schema.py -> Critic

Each step needs the output of the previous one, so inside one student there is no parallelism.

## Measured durations (Git commit vs. push run, 2026-12-17, from the Claude Code terminal)
| Step | student_01 | student_02 |
|---|---|---|
| Researcher | ~8 s | ~9 s |
| Grader | ~9 s | ~11 s |
| check_grade.py | < 1 s | hung, killed at 120 s timeout, rerun < 1 s (see note) |
| Critic | ~6 s | not run (HITL stop, score 1/10 < 5) |
| **Agent time on critical path** | **~23 s** | **~20 s** |
| Lead wall-clock for the whole student | ~46 s | not recorded (inflated by the 120 s hang) |

The difference between agent time and wall-clock is Lead overhead (reading state files, writing progress.md and decisions.md).

Note: in the student_02 run, check_grade.py blocked waiting on stdin when the Lead ran it by hand (stdin left open). The Bash tool's 120 s timeout stopped it; the Lead reran it with stdin closed and it passed. This is a bug in the hook, not normal latency, so it is excluded from the agent time above.

## Critical path
For one student, every task is on the critical path:
total latency = T(Researcher) + T(Grader) + T(hooks) + T(Critic)
student_01 = 8 + 9 + ~0 + 6 = ~23 s of agent time.

## Slack (float)
- **Within one student:** slack = 0 for every step (strict dependency chain).
- **Across students:** pipelines are independent. Run in parallel, total time would be the longest pipeline (~23 s) instead of the sum (~43 s). student_02's pipeline would have about 3 s of slack (23 - 20).
- Currently students are processed sequentially. Running them in parallel is the main latency optimization available.

## Optimization opportunities
1. Run independent students in parallel (largest gain).
2. Skip the Critic when the score is below 5 (already done: HITL stop).
3. Keep subagent reports short (under 300 words) so the Lead's context stays small.
