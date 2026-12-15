---
name: assess-iteration
description: Assess the next THRIVE chatbot iteration before Claude implements it. Recommend one branch or clearly separated tasks in separate worktrees based on dependencies and integration cost.
---

# Assess an iteration

Read `AGENTS.md`, `PLAN.md`, `WORKFLOW.md` when available, and the active iteration specification if one exists. Inspect the relevant code and tests, the current branch and working tree, and the proposed base on local `main`. Identify the next planned iteration without starting implementation.

## Decide how to work

- Break the objective into concrete tasks. Identify shared files, data models, interfaces, tests and ordering dependencies.
- Prefer one branch cut from local `main` in the existing working directory when tasks depend on each other or parallel work would add little value. Codex can review the same candidate after Claude stops editing.
- Recommend separate worktrees for Claude agents only when tasks can progress independently with clear file ownership and agreed interfaces, and the expected time or review benefit exceeds the cost of integration. Consider the combined change budget and test requirements.
- For parallel work, propose a shared base, task branches, owned files, interface agreement, integration branch, combined checks and review of the integrated candidate. Avoid simultaneous edits in the same working directory.
- Identify any design decisions or unknowns that need the maintainer's input before implementation.

## Report

State the iteration objective, relevant files, recommended approach and why. If parallel work is useful, give the task split and integration order. Otherwise give the sequential order. Include proposed acceptance criteria, checks, budget and risks, and stop for the maintainer's scope approval.

This assessment does not authorize implementation, delegation, worktree creation, commits, merges or pushes. Show any proposed Git commands before running them under the repository's Git learning rules.
