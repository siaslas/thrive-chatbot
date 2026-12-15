---
name: review-iteration
description: Independently review a local implementation candidate against its approved iteration scope, acceptance criteria, and test plan. Use only when the maintainer asks for a review.
---

# Review an iteration

Review a completed Claude implementation candidate for the THRIVE chatbot. This skill is for local iteration
reviews; use the repository's PR review process when the maintainer asks for a GitHub pull request review.

## Before reviewing

1. Read `AGENTS.md`, `WORKFLOW.md`, and the active iteration specification when present. Treat the approved scope,
   acceptance criteria, base commit, and test plan as the review contract. If the review target or base is ambiguous,
   ask which candidate to review instead of guessing.
2. Confirm the branch, `HEAD`, and working tree. Prefer the specified base and candidate SHAs. If the candidate is
   uncommitted and the maintainer clearly asks to review those changes, review the staged, unstaged, and relevant
   untracked files as a provisional working-tree candidate; state that it has no candidate commit SHA.
3. Identify the complete diff and changed files before assessing behavior. If the diff is truncated or too large to
   inspect fully, say which parts were not reviewed.

## Review

- Compare the candidate with the approved scope and acceptance criteria. Check correctness, plausible edge cases,
  regressions, data integrity, security and privacy, test coverage, and the agreed change budget.
- For search and data changes, pay particular attention to ranking, filters, article identity, sheet parsing,
  cache validation, and the rule that answers come only from the library.
- Review tests for whether they exercise the new behavior and can fail when it breaks. Tests must not call the paid
  Claude API; use fakes as the repository instructions require.
- Run only the verification commands in the approved iteration plan, or commands the maintainer explicitly asks
  you to run. Report the exact commands and actual results. If a check was not run, label it unverified.
- Report only actionable findings supported by the inspected code. Include the severity, verified file and line,
  the failing scenario or impact, and a focused suggested correction. Ignore pure style unless it hides a bug.
- Follow `WORKFLOW.md`'s iteration review report when available. If it is unavailable, report the iteration, base
  and candidate (or working-tree state), scope and budget, changed files and counts, acceptance evidence, checks
  and results, findings, unverified risks, recommendation, walkthrough status, and pending human approval.

## Boundaries

- A review is on demand; do not start one merely because a branch or diff exists.
- Do not edit code, tests, or project files; do not fix findings, commit, push, post PR comments, merge, deploy, or
  approve on the maintainer's behalf.
- A recommendation of `READY FOR HUMAN REVIEW` means no blocking finding was identified; it is not human approval.
- Do not start another iteration. Leave acceptance and merge decisions to the maintainer.
