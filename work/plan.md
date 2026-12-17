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
   3. Run `py -3 .claude/hooks/check_grade.py --manual`.
   4. Delegate to `critic` (verdict PASS / ITERATE).
   5. If ITERATE and turns remain, send corrections back to `grader`; else NEEDS_HUMAN_REVIEW.
3. Lead summarizes results in work/progress.md.

## Students
- student_01
- student_02

## Constraints
- maxTurns = 3, recursion depth = 1
- HITL if score < 5/10, plagiarism, or empty file
