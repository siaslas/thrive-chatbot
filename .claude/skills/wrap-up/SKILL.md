---
name: wrap-up
description: End-of-iteration check - run the tests and evaluation, then bring the plan and fix log up to date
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

1. Read `AGENTS.md` and `PLAN.md`. If they are missing or older on this branch than on
   `docs/fix-log`, say so before editing anything.
2. Run the tests and the evaluation (commands in `AGENTS.md`). Record the real results, including the branch and
   date. Say what was skipped or could not run.
3. Update only what this iteration changed:
   - `PLAN.md`: status, decisions, test results, open decisions and next steps.
   - `docs/fix-log/THRIVE_fix_log.tex`: after a fix, add an entry with the same parts as the existing ones.
4. Do not write push, pull request, merge or CI status into any document. Git and GitHub already record it.
5. If the fix log changed, rebuild the PDF next to the source:

   ```bash
   cd docs/fix-log && latexmk -pdf -outdir=. -auxdir="$(mktemp -d)" THRIVE_fix_log.tex
   ```

6. Show a short summary of the changes and stop. Do not commit, push or open a pull request unless asked.
