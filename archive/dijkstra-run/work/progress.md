# Progress

| Student | Researcher | Grader | check_grade | Critic | Turns | Status |
|---|---|---|---|---|---|---|
| student_01 | done | done (9/10) | OK | PASS | 1 | DONE |
| student_02 | done | done (2/10) | OK | not run (HITL stop) | 0 | NEEDS_HUMAN_REVIEW |

## Log
- 2026-12-17: student_01 started. Researcher delegated (read-only analysis of submissions/student_01.md).
- 2026-12-17: Researcher complete. Not empty, no plagiarism signal vs student_02, indicative 9-10/10. Grader delegated to write grades/student_01_grade.md.
- 2026-12-17: Grader wrote grades/student_01_grade.md, TOTAL 9/10 (complexity 3/4 on a judgment call). check_grade.py: OK. Critic delegated.
- 2026-12-17: Critic verdict PASS (no corrections). student_01 DONE, TOTAL 9/10, no HITL flags. student_02 not yet processed (not requested in this run).
- 2026-12-17: student_02 started. Researcher delegated (read-only analysis of submissions/student_02.md).
- 2026-12-17: Researcher complete. Wrong negative-weight claim, wrong complexities (O(V log V), O(V^2)). Indicative total 1-2/10, likely HITL. Grader delegated to write grades/student_02_grade.md.
- 2026-12-17: Grader wrote grades/student_02_grade.md, TOTAL 2/10 (Edge Weight 0/4, Time Complexity 1/4, Clarity 1/2). check_grade.py: OK.
- 2026-12-17: NEEDS_HUMAN_REVIEW for student_02, reason: total 2/10 < 5 (HITL rule 1). Critic step not run, per HITL stop. Final grade not finalized; human must confirm before grades/final/.
