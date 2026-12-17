# Decisions

| # | Decision | Rationale |
|---|---|---|
| 1 | Orchestrator-Workers + Evaluator-Optimizer | Clear separation of decider, doer, checker |
| 2 | Python hooks instead of .sh | Works natively on Windows |
| 3 | Critic has Bash but no Write/Edit | Can run validators but cannot change files |
| 4 | Grades written idempotently (overwrite) | Reruns are safe and produce no duplicates |
| 5 | Escalate on score < 5, plagiarism, empty file | Human judgment for high-stakes cases |
| 6 | maxTurns=3, depth=1, fallback NEEDS_HUMAN_REVIEW | Prevents infinite loops and runaway cost |
| 8 | student_02 escalated to NEEDS_HUMAN_REVIEW at 2/10 without running the Critic | HITL rule 1 (total < 5) requires stopping. Time complexity scored 1/4 rather than 0/4 as a judgment call (both bounds wrong, but partially explained). |
| 7 | student_01 time-complexity scored 3/4, not 4/4 | Bounds and per-operation reasons are correct, but the submission never explicitly contrasts Dijkstra with Bellman-Ford as rubric 4-pt band requires. Critic agreed (PASS). |
| 9 | Added validate_schema.py (strict Pydantic, Stop hook) | Enforces score maxima, total = sum of criteria, and escalation flags in code instead of by prompt |
| 10 | Schema hook skips with a warning if pydantic is missing | Bare `python` on this machine (MSYS) has no pydantic; avoids blocking the Stop hook |
