# Git: commit vs. push

## What git commit does
`git commit` saves a snapshot of the changes you have staged (with `git add`) into your local repository. Every commit has a message describing the change and an ID, so you can go back to it later. Committing happens only on your own computer: it does not talk to GitHub or any other server, so it works offline.

## What git push does
`git push` sends the commits from your local repository to a remote repository, for example GitHub. After pushing, your teammates can pull your commits and see your work.

## The difference
Commit is local: it records history on your machine. Push is remote: it shares that history with others. You can make many commits and push them all at once later.

## Example
```
git add login.py
git commit -m "Fix login bug"
git push origin main
```
After the first two commands the fix exists only on my laptop. After `git push`, it is on GitHub.
