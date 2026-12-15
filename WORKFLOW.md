# Human-in-the-loop, dual-agent development workflow

## Purpose

Optimize for consistent, reviewable progress rather than maximum code generation. Start with an empty folder and a project idea. Claude Code owns implementation; Codex owns independent review, documentation, project tracking and review walkthroughs. The human owns scope, technical decisions, approvals and merges. This document is an operating guide for both agents, not authorization to execute any task.

## 1. Core operating rules

- Work in milestones, iterations and tasks. A milestone delivers a functional capability; an iteration is a small, independently reviewable increment; a task is an individual assignment.
- Never start implementation without explicit human approval of the iteration scope.
- Never start another iteration automatically, even if work finishes early.
- Keep code changes small enough for the human to read and understand. Parallelism must fit within the combined iteration budget.
- Claude implements and fixes code; Codex reviews independently and updates documentation. Codex must not edit application source or tests unless the human explicitly changes this responsibility.
- Do not merge into main, deploy, expand scope, or approve on behalf of the human.
- Preserve unfinished work and its status at session end; resume rather than starting additional work.
- Treat agent instructions as behavioral controls; use permissions, protected branches and CI for enforceable boundaries.

## 2. Responsibility matrix

| Activity | Owner |
|---|---|
| Project vision, priorities, scope and final decisions | Human |
| Architecture proposals and implementation planning | Claude Code |
| Architecture evaluation and milestone/iteration tracking | Codex |
| Source code, configuration, tests, debugging and refactoring | Claude Code |
| Independent code review, regression/security checks and test verification | Codex |
| Resolving confirmed findings | Claude Code |
| Human-facing code walkthrough, documentation and changelog | Codex |
| Scope approval, code acceptance and merge/deployment authorization | Human |

## 3. Phase zero: initialize an empty project

1. Human describes the project idea, intended users, constraints and success criteria.
2. Claude researches architecture and stack options without implementing application code.
3. Codex evaluates the options, identifies risks and prepares requirements and an initial roadmap.
4. Human approves stack, architecture and foundation scope.
5. Codex establishes project documentation and agent instructions; Claude initializes Git, application structure, tooling and tests within the approved scope. If Git is already initialized, preserve its history.
6. Codex reviews the foundation; human reviews and approves the baseline. Create a committed baseline before creating implementation worktrees.

Suggested repository layout (adapt to the actual project; do not create empty files solely to match this tree):

```text
project/
├── AGENTS.md                 # Codex instructions and shared rules
├── CLAUDE.md                 # Claude instructions; import shared rules as appropriate
├── WORKFLOW.md               # This operating guide
├── README.md
├── CHANGELOG.md
├── docs/
│   ├── VISION.md
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   ├── DECISIONS.md
│   ├── milestones/
│   ├── iterations/
│   ├── reviews/
│   └── sessions/
├── .claude/
│   ├── agents/
│   ├── skills/
│   └── settings.json
├── .agents/skills/           # Codex skills
├── .github/workflows/        # CI, when appropriate
├── src/
└── tests/
```

Add an explicit instruction to `AGENTS.md` and `CLAUDE.md` to read `WORKFLOW.md` before acting. Keep role-specific rules in the respective instruction files; avoid importing Codex-only restrictions into Claude's role. Keep credentials out of committed configuration.

## 4. Milestones, iterations and tasks

A milestone represents a complete functional capability, usually delivered across several sessions. An iteration should deliver a coherent, testable change, normally within one session. If an iteration exceeds the review budget, split it at a meaningful boundary. An iteration may span multiple sessions, but do not open a second unapproved iteration.

Example roadmap for a task-management application:

| Milestone | Example iterations |
|---|---|
| M0 — Foundation | Approve architecture; initialize application and testing |
| M1 — Task management | Model and validation; creation; listing; editing/deletion |
| M2 — User interface | Layout; task list; creation form; loading/error states |
| M3 — Authentication | Design; registration; login/session; protected routes |
| M4 — Production readiness | Security; performance; deployment configuration |

This is illustrative, not a mandatory feature sequence. Choose dependencies and security boundaries based on the actual project. Every milestone requires a Codex completion review and human approval.

### Iteration specification template

```markdown
# Iteration ID — Title
- Milestone:
- Status: PLANNED
- Base commit:
- Objective:
- In scope:
- Out of scope:
- Acceptance criteria:
- Architecture/interfaces:
- Agent assignments and file ownership:
- Combined change budget:
- Tests and verification commands:
- Risks and dependencies:
- Human scope approval:
- Candidate commit:
- Review report:
- Human final approval:
```

## 5. One-hour development session

| Time | Activity | Owner |
|---|---|---|
| 0–5 min | Briefing: current status, pending findings, next iteration | Codex |
| 5–15 min | Propose plan and approve scope | Claude + human |
| 15–35 min | Implement and test; parallelize only approved tasks | Claude |
| 35–45 min | Independently review candidate changes and tests | Codex |
| 45–55 min | Read code, ask questions, inspect behavior | Human + Codex |
| 55–60 min | Record progress, approve or defer, close session | Human + Codex |

These are planning budgets, not guarantees. Protect human review time. If work is incomplete, stop at a safe checkpoint and resume next time. If a review needs longer, defer approval. Do not fill spare time with unsolicited coding.

## 6. Default iteration budget

| Constraint | Initial default |
|---|---|
| Functional objectives | 1 |
| Changed source and test lines (additions + deletions) | 100–150 combined; use 150 as initial ceiling |
| Changed source/test files | Target 3–5 total |
| Parallel Claude implementation agents | 1–2 |
| Codex review agent | 1 |
| Automated correction cycles | At most 1 before human escalation |
| Unapproved active iterations | 1 maximum |
| Automatic merging, deployment and next-iteration execution | Disabled |

These are adjustable human-approved defaults, not universal standards. Complex or security-sensitive code may require smaller changes and longer review. Report generated files, lockfiles, documentation and configuration separately; they still require appropriate review. Never game the budget by compressing code or splitting commits to hide total changes. Ask before exceeding scope or budget.

Use the approved base commit and the integrated candidate for measurement, not separate agent totals:

```bash
git diff --stat "$BASE" "$CANDIDATE"
git diff --numstat "$BASE" "$CANDIDATE"
git diff --name-status "$BASE" "$CANDIDATE"
```

Record real commit SHAs in the iteration file. Ensure all intended changes, including new files, are committed to the candidate; inspect working tree status separately. Review binary files and generated changes separately. The commands report metrics; they do not themselves enforce a limit.

## 7. Controlled parallel development

Parallelize activities rather than maximizing simultaneous code writers. For example, Claude A implements task creation (80 changed lines); Claude B writes tests against an agreed interface (70 changed lines); Codex prepares acceptance checks, investigates dependency risks and outlines documentation without modifying application code. If implementation and tests cannot be separated safely, use one Claude agent.

Suggested Git layout:

| Branch/workspace | Owner | Purpose |
|---|---|---|
| main | Human | Approved project state |
| iteration/005 | Integration | Combined candidate |
| iteration/005-impl | Claude A | Implementation |
| iteration/005-tests | Claude B | Tests |
| iteration/005-docs | Codex | Documentation only, when isolation is useful |

Create worktrees from a common approved base commit. Assign nonoverlapping file ownership and establish interface contracts before work begins. Do not assume separate worktrees share uncommitted changes. Commit task changes, integrate into the iteration branch (not main), run combined tests, and have Codex review the exact integrated candidate commit. Documentation should describe the verified candidate, not speculative behavior. Re-review any material changes after review.

Example from a clean repository with an approved baseline:

```bash
git worktree add -b iteration/005 ../project-005 main
git worktree add -b iteration/005-impl ../project-005-impl iteration/005
git worktree add -b iteration/005-tests ../project-005-tests iteration/005
```

Open separate VS Code terminals in the respective implementation and test directories and run `claude`. Alternatively, use Claude's `--worktree` option where supported, ensuring its base branch is appropriate. Do not have multiple agents editing the same working tree simultaneously. For a small iteration, a single Claude worktree and a separate read-only Codex review session suffice.

## 8. Iteration state machine

| State | Transition condition |
|---|---|
| PLANNED | Codex prepares scope; Claude proposes implementation |
| APPROVED | Human explicitly approves scope and budget |
| IMPLEMENTING | Claude implements approved tasks |
| REVIEWING | Integrated candidate is committed; Codex verifies |
| HUMAN_REVIEW | Codex reports findings and leads walkthrough |
| DOCUMENTING | Human accepts implementation; Codex synchronizes docs |
| COMPLETED | Human approves final candidate and merge; record outcome |

Blocking findings return the iteration to IMPLEMENTING within approved scope; significant scope changes require new approval. If the session ends, retain the current state and record why work paused. If the final candidate changes materially after approval, review it again. Record candidate commit IDs and actual approvals, never infer approval from silence.

## 9. Reusable skills

These are repository-specific custom skills, not built-in commands. Skills with a listed file path are available;
the other entries remain proposals.

| Skill | Owner | Purpose |
|---|---|---|
| initialize-project | Codex | Establish project documentation |
| plan-milestone | Codex | Break capabilities into iterations |
| start-session | Codex | Summarize state and propose next work |
| plan-iteration | Claude | Propose scoped implementation |
| implement-iteration | Claude | Implement within approved budget (`.claude/skills/implement-iteration/SKILL.md`) |
| parallel-tasks | Claude | Delegate isolated assignments |
| review-iteration | Codex | Independently verify candidate (`.agents/skills/review-iteration/SKILL.md`) |
| code-walkthrough | Codex | Explain actual code one section at a time |
| resolve-findings | Claude | Fix confirmed issues |
| sync-documentation | Codex | Update affected documentation |
| close-session | Codex | Record progress and next steps |
| review-milestone | Codex | Validate completed capability |

### Example Claude skill: `.claude/skills/implement-iteration/SKILL.md`

```markdown
---
name: implement-iteration
description: Implement one human-approved development iteration.
disable-model-invocation: true
---
Read WORKFLOW.md and the active iteration specification.
Confirm explicit scope approval, base commit, file ownership and budget.
Delegate only approved independent tasks in isolated worktrees.
Implement the smallest coherent change and run relevant tests.
Report changed files, commits, test results and remaining risks.
Stop at the approved boundary; never merge main, deploy or start another iteration.
Request approval before expanding scope or exceeding the budget.
```

### Example Codex skill: `.agents/skills/code-walkthrough/SKILL.md`

```markdown
---
name: code-walkthrough
description: Guide the human through the exact iteration changes.
---
Read WORKFLOW.md, the iteration specification and the candidate diff.
For each logical code section, explain why it changed, execution flow,
design decisions, edge cases, risks and relevant tests.
Reference actual file paths and line ranges. Present one section at a time.
Wait for the human before advancing. Do not edit source or approve changes.
```

## 10. Independent review and human walkthrough

Codex reviews the actual base-to-candidate diff against acceptance criteria, inspects surrounding code, verifies relevant tests where possible and checks for bugs, security issues, regressions, architecture violations, missing tests and budget/scope violations. Distinguish verified findings from hypotheses. Do not claim tests passed unless actually executed successfully; report unavailable checks.

### Review report template

```markdown
# Iteration review
- Iteration ID:
- Base SHA / candidate SHA:
- Scope and budget compliance:
- Changed files; additions/deletions:
- Acceptance criteria and evidence:
- Tests/checks executed and results:
- Blocking findings (severity, file:line, evidence, suggested action):
- Nonblocking findings and tradeoffs:
- Unverified checks / residual risks:
- Recommendation: BLOCKED / READY FOR HUMAN REVIEW
- Human walkthrough status:
- Human approval: pending
```

Example (illustrative only): `src/tasks/service.ts` +58/-10, `src/tasks/schema.ts` +14/-4, `tests/tasks.test.ts` +40/-0 = 126 changed lines across 3 files. A report may state that 12 tests, type checking and lint passed only if those checks were actually run. Codex's recommendation is not approval.

During the walkthrough, the human reads the actual diff in VS Code. Codex explains one logical section at a time: what changed, why, how it executes, tradeoffs, edge cases and tests. The human may request revisions or defer acceptance.

## 11. Documentation and session closure

Codex maintains only documentation affected by the work: README, CHANGELOG, architecture, requirements, roadmap, decisions, iteration specifications, review reports and session handoffs. Add API or known-issues documents when useful. Avoid duplicated records and unnecessary paperwork. Mark roadmap items completed only when genuinely approved; do not rewrite requirements to conceal implementation gaps.

### Session handoff template

```markdown
# Session — Date
- Active milestone / iteration:
- Current state:
- Base and candidate commits / worktrees:
- Approved scope and budget:
- Completed work:
- Test results and review findings:
- Human decisions and approval status:
- Unfinished work / blockers:
- Next recommended action (not authorized automatically):
```

## 12. Plugins, integrations and safeguards

Start with Git, GitHub (if hosting remotely), worktrees where needed and automated tests. Add GitHub Actions for CI, official documentation MCP servers for current API references, Playwright for web application testing, and optionally Figma, Linear or Sentry if the project needs them. Prefer least-privilege access; avoid production credentials and unnecessary write permissions.

Use Claude hooks and CI scripts for approved file-scope checks, combined diff budget checks, formatting, test validation, completion summaries and notifications. Protect main with required CI and human-controlled merge authorization when the hosting plan supports it. Treat any automated review as advisory, not human approval. Do not configure automation to silently start the next iteration. A budget check must include all intended committed changes and flag unexpected files; use explicit exceptions approved by the human.

## 13. Recommended daily commands

After creating the custom skills, a typical session is:

| Step | Interface | Action |
|---|---|---|
| 1 | Codex | `$start-session` |
| 2 | Claude | `/plan-iteration` |
| 3 | Human | Approve scope and budget |
| 4 | Claude | `/implement-iteration` |
| 5 | Codex | `$review-iteration` |
| 6 | Claude | `/resolve-findings` if required and approved |
| 7 | Codex | Re-review candidate if changed; `$code-walkthrough` |
| 8 | Human | Accept code or defer |
| 9 | Codex | `$sync-documentation`, `$close-session` |
| 10 | Human | Approve final candidate and merge when ready |

Custom skill invocation syntax depends on the installed client version. If unavailable, invoke by name in natural language. Do not assume a proposed skill exists until it has been created and verified.

## 14. Recommended desktop environment

Use two primary workspaces:

- **VS Code + Claude Code CLI in the integrated terminal:** primary engineering workspace. Inspect source, Git diffs, run tests, manually edit and manage one or two isolated Claude sessions. The Claude VS Code extension is optional for visual interaction.
- **ChatGPT desktop / Codex interface:** independent management and review workspace. Maintain project status, reviews, documentation and human walkthroughs. Use separate threads when useful, but rely on committed project records rather than assuming thread context is shared.

ChatGPT Chat or Work can support early ideation and research. Claude Desktop is optional and not required for this workflow. The Codex IDE extension is optional for convenient in-editor review. Use the desktop or CLI alternatives available on the actual operating system and subscription.

For Codex review, explicitly open the integrated iteration workspace or provide the candidate commit and base SHA. Avoid reviewing a stale main branch. During parallel implementation, Codex can prepare review criteria against the approved specification while Claude works, without changing the same files. After integration, Codex verifies the candidate and the human reads the diff in VS Code.

Optional VS Code extensions: Claude Code, GitLens, GitHub Pull Requests, Error Lens, Markdown All in One, Playwright (web projects), Codex. Install only those that help the project.

## 15. Starter kit and implementation status

The intended reusable starter kit consists of agent instruction files, the 12 custom skills, milestone/iteration/review/session templates, optional worktree and budget scripts, approval checks and CI configuration. This document defines the workflow and includes illustrative templates; it does not install skills, create Git branches, configure hooks or CI, enforce permissions, or establish a live project. Codex should inspect the actual repository, propose the smallest necessary setup changes and obtain approval before creating those components. Do not overwrite existing instructions or assume the generic example stack applies.

## 16. Official reference links

- [Codex documentation](https://developers.openai.com/codex/)
- [Iterating development workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)
- [Codex custom review rules](https://developers.openai.com/blog/custom-code-review-rules-for-codex)
- [Codex long-horizon tasks](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex)
- [Codex worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees)
- [Claude Code overview](https://code.claude.com/docs/en/overview)
- [Claude Code VS Code](https://code.claude.com/docs/en/vs-code)
- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)
- [Claude Code MCP](https://code.claude.com/docs/en/mcp)

These links are carried forward from the earlier workflow discussion or provided as general documentation entry points; verify current feature availability and syntax before implementing integrations. The suggested budgets, paths and examples are defaults, not tested project-specific configurations.

**Operating principle: Claude builds, Codex verifies and documents, and the human controls the pace and approves every increment.**
