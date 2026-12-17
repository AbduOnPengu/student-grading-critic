# Grade: student_01

Rubric: rubric/rubric.md (Git Rubric: commit vs. push, 10 points)
Submission: submissions/student_01.md

## Scores
- Commit Concept: 4/4 - The submission says `git commit` "saves a snapshot of the changes you have staged (with `git add`) into your local repository" with "a message describing the change and an ID", and that it "does not talk to GitHub or any other server", which meets every element of the 4-point descriptor.
- Push Concept & Difference: 3/4 - It correctly states that `git push` "sends the commits from your local repository to a remote repository, for example GitHub" so teammates can "pull your commits and see your work", and it states the difference clearly ("Commit is local... Push is remote"). It does not mention that a push can be rejected when the remote has commits you lack, or that you must pull first, so it falls short of the 4-point descriptor.
- Clarity & Example: 2/2 - The document is organized under clear headings, uses correct terminology (staged, snapshot, local repository, remote), and includes a concrete command sequence (`git add login.py`, `git commit -m "Fix login bug"`, `git push origin main`) with an explanation of what each step changes.

## Feedback
Your explanation of commit and push is accurate, well organized, and clearly separates local history from shared remote history. To reach full marks, add one point about what happens when a push is rejected: if GitHub already has commits you do not have locally, you must `git pull` (and resolve any conflicts) before your push will succeed. Keep up the clear use of examples.

## Flags
none

TOTAL: 9/10
