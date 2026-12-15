---
name: implement-iteration
description: Plan and implement one explicitly approved THRIVE chatbot iteration within its agreed scope.
disable-model-invocation: true
---

# Implement one iteration

Read `AGENTS.md`, `PLAN.md`, and `WORKFLOW.md` before acting. If `WORKFLOW.md` is not in the repository, ask the user to provide or locate it before relying on its project-specific requirements. Read the active iteration specification when one exists.

## Before implementation

1. Inspect the current branch, working tree, and base commit. Preserve existing user changes.
2. If the user has not explicitly approved this iteration's scope, prepare a proposal only. State the objective, included and excluded work, acceptance criteria, interfaces, file ownership, test commands, risks, base commit, and combined source/test change budget. Stop and wait for the user's approval.
3. After approval, work only on that iteration and within its agreed budget. Use an isolated worktree when other agents or workspaces may edit the repository. For parallel tasks, use separate worktrees, nonoverlapping file ownership, and an agreed interface.

## Implementation

- Make the smallest coherent change that meets the approved acceptance criteria.
- Add or update tests for new behavior. Tests must not call the paid Claude API.
- Run only the checks in the approved iteration specification. Report each command and its actual result.
- Do not change the design, expand scope, exceed the approved budget, start another iteration, merge, deploy, or push. Stop and ask the user if a blocker requires any of those changes.
- Do not commit unless the user explicitly authorizes commits for this iteration.

## Stop and report

Stop when the approved work is implemented and checked, or when blocked. Report the base and candidate commit IDs, changed files, combined source/test line count, commands and results, unresolved issues, and working-tree state. Hand the candidate to Codex for independent review. Do not describe it as accepted or complete until the human approves it.
