# Decisions

| # | Decision | Rationale |
|---|---|---|
| 1 | Orchestrator-Workers + Evaluator-Optimizer | Clear separation of decider, doer, checker |
| 2 | Python hooks instead of .sh | Works natively on Windows |
| 3 | Critic has Bash but no Write/Edit | Can run validators but cannot change files |
| 4 | Grades written idempotently (overwrite) | Reruns are safe and produce no duplicates |
| 5 | Escalate on score < 5, plagiarism, empty file | Human judgment for high-stakes cases |
| 6 | maxTurns=3, depth=1, fallback NEEDS_HUMAN_REVIEW | Prevents infinite loops and runaway cost |
| 9 | Added validate_schema.py (strict Pydantic, Stop hook) | Enforces score maxima, total = sum of criteria, and escalation flags in code instead of by prompt |
| 10 | Schema hook skips with a warning if pydantic is missing | Bare `python` on this machine (MSYS) has no pydantic; avoids blocking the Stop hook |
| 11 | Homework topic changed to Git commit vs. push (3 criteria, 4/4/2 pts) | The grading pipeline is topic-independent; a familiar topic makes grades easy to verify by any reviewer. Old Dijkstra run (and its decisions #7, #8) archived in archive/dijkstra-run/ |
| 12 | Hooks run with `py -3` (Windows Python launcher) instead of `python` | Bare `python` is MSYS Python with no pip, so pydantic could not be installed and validate_schema.py skipped itself (fail-open). Plain `py script.py` follows the `#!/usr/bin/env python3` shebang back to MSYS Python, so an explicit `-3` is required. Supersedes #10's workaround |
| 13 | check_grade.py gets a `--manual` flag; agents run it by hand with that flag | In the Git run the Lead ran it manually with stdin left open; it blocked until the 120 s Bash timeout. As a Stop hook it still reads JSON from stdin |
| 14 | student_02 (1/10) escalated to NEEDS_HUMAN_REVIEW and the Critic was not run | CLAUDE.md HITL rule 1 (total < 5/10) says stop and mark NEEDS_HUMAN_REVIEW. The grade file was still written so the human reviewer has a scored record. Critic skipped because the pipeline stops at escalation |
