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
