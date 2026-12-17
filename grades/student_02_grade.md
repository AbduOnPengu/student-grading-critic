# Grade: student_02

Rubric: rubric/rubric.md (Git Rubric: commit vs. push, 10 points)

## Scores
- Commit Concept: 0/4 - The student states that "git commit is how you upload your code to GitHub" and that "your changes go to the server," which is the incorrect claim the rubric lists for 0 points; staging, local snapshots, and commit messages are not mentioned.
- Push Concept & Difference: 0/4 - The student says push is "basically the same thing as commit, it just does it faster" and that the choice "does not really matter," so push is described incorrectly and no local-vs-remote difference is given.
- Clarity & Example: 1/2 - The answer is short and sits under a heading, so it is understandable, but the terminology is imprecise (commit is described as uploading to GitHub) and there is no command sequence or concrete example.

## Feedback
Your answer has a clear heading and is short, which helps. The main issue is the core concept: `git commit` saves a snapshot of your staged changes in your local repository and does not contact GitHub or any server. `git push` is a separate step that uploads those local commits to a remote repository such as GitHub, and it can be rejected if the remote has commits you do not have yet, so you must pull first. Review the commit/push difference and add a short example command sequence (for example `git add`, `git commit -m "..."`, `git push`).

## Flags
low score

TOTAL: 1/10
