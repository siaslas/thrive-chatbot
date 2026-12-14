---
name: wrap-up
description: Summarize a completed iteration, report relevant checks, and update applicable project documentation
disable-model-invocation: true
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*)
---

# Wrap up an iteration

## Git right now

Status:
!`git status -sb || true`

Branches:
!`git branch -avv || true`

Recent commits:
!`git log --oneline -n 10 || true`

## Steps

1. Read the repository's contributor instructions and the task's plan or acceptance criteria if those files exist.
   Do not assume a local or personal workflow file is part of the project.
2. Run the checks relevant to the completed work, following the repository's documented commands. Report the
   exact commands and actual results, including anything skipped or blocked.
3. Update project documentation only when the repository instructions or task call for it. Keep notes accurate
   to the changes made; do not add personal workflow notes or claim unrun checks passed.
4. Summarize the changes, checks, and remaining issues. Do not commit, push, merge, or open a pull request unless
   asked.
