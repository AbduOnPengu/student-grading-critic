# Student Grading Critic

SENG456 (Agent Orchestration & Multimodal Systems) term project.

A multi-agent Claude Code system that grades student homework against a rubric, where the agent that writes a grade never approves it, important rules are enforced in code, and risky cases go to a human.

## Team
- Goweiya Elgasim (220208617)
- Gumana Elgasim (220208618)
- Abdullah Al Tamsha (230208916)
- Amgad Qaid (220208640)

## How it works
`Researcher -> Grader -> hooks (check_grade.py, validate_schema.py) -> Critic`, coordinated by a Lead agent.

| Role | Agent | Can write |
|---|---|---|
| Decider | Lead (`CLAUDE.md`) | `work/*.md` only |
| Doer | Researcher (`.claude/agents/researcher.md`) | nothing (read-only) |
| Doer | Grader (`.claude/agents/grader.md`) | `grades/*_grade.md` only |
| Checker | Critic (`.claude/agents/critic.md`) | nothing |

- **Hard rules:** `.claude/hooks/` (exit code 2 = blocked) and `.claude/settings.json` (permissions).
- **Human review** (`NEEDS_HUMAN_REVIEW`) when the score is under 5/10, plagiarism is suspected, the file is empty, or Grader and Critic disagree after 3 turns.
- **Durable state:** `work/` (plan, progress, decisions, runbook, critical path).

## Folder guide
- `rubric/rubric.md` – the grading rubric (demo topic: git commit vs. git push)
- `submissions/` – student answers (read-only)
- `grades/` – grade files written by the Grader
- `docs/architecture.md` – architecture diagram
- `archive/` – earlier runs (old Dijkstra topic, previous Git runs)
- `Student Grading Critic.pptx` – presentation slides with the demo video

## Run it
Requires Claude Code and Python 3 with pydantic (`py -3 -m pip install pydantic`). From the project folder, start `claude` and enter:

```
Grade submissions/student_01.md following CLAUDE.md. Follow the DAG, update work/progress.md.
```

Check a grade by hand: `py -3 .claude/hooks/check_grade.py --manual`
