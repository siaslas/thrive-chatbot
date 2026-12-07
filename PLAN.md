# Plan: THRIVE chatbot v2

Last updated: 2026-12-07. Status: planning. Nothing in v2 is built yet.

## Goal

A chatbot that holds a conversation about the THRIVE literature review, including follow-up questions,
and answers only from the library with links to its sources.

## Decided

- v2 is a new implementation from scratch. v1 stays as a reference.
- Conversation with follow-ups is the defining feature.
- Use Claude, paid for through the nonprofit's Claude subscription.
- Limit usage per user to manage load and avoid running out of usage.
- One branch per major change, in iterations, each reviewed before the next.

## Claude access (confirm first)

A claude.ai subscription login cannot power the app. The app needs a Claude Console API key.
As of December 2026, Team plans (including nonprofit Team) include monthly API credits
($20 per Standard seat, $100 per Premium seat, pooled, capped at $500, no rollover). A plan Owner
claims them by linking a Console organization. Pro and Enterprise plans do not include them.
Details: https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers

## Usage limits (starting proposals, to tune after testing)

| Limit | Proposed value |
|---|---|
| Messages per user per minute | 5 |
| Messages per user per day | 30 |
| Characters per message | 1,000 |
| Turns per conversation | 15, then start a new one |
| Output tokens per reply | 500 |
| Requests to Claude in progress at once | 5, others wait briefly |
| App-wide daily budget | monthly budget / 30; pause replies when reached |

Also: set a spend limit in the Console, honor `retry-after` on rate-limit errors, show a clear message
when a limit is reached, and record token use per request.

## Iterations

| # | Branch | Work | Done when |
|---|---|---|---|
| 1 | `docs/v2-design` | Design note: stack, hosting, where v2 code lives, how follow-ups drive search, cost per conversation | Design approved |
| 2 | `feat/v2-retrieval` | Load the sheet and search it | Tests cover the v1 lessons below; evaluation score recorded |
| 3 | `feat/v2-conversation` | Claude answers with sources and handles follow-ups, in the terminal | Scripted multi-turn conversations pass; off-library questions are declined |
| 4 | `feat/v2-limits` | Usage limits, budget stop, error handling | Each limit has a test |
| 5 | `feat/v2-web` | Web chat page and feedback | Reviewer can hold a conversation in the browser |
| 6 | `feat/v2-evaluation` | Real user questions, ranking and answer-accuracy checks | Baseline agreed with the nonprofit |
| 7 | `feat/v2-deploy` | Hosting, secrets, monitoring | Nonprofit can use it |

## Lessons from v1 (v2 must not repeat these)

- Keyword-only matches were dropped when no area filter was selected.
- Results were matched to articles by title, hiding one of each same-titled pair. Match by ID.
- Real questions starting with "help" or "how do I" got the canned introduction.
- A successful but invalid download could overwrite the good cached sheet. Validate before saving.
- The evaluation counted off-topic results with a warning as a pass.

## Open decisions

- [ ] Which Claude plan does the nonprofit have, how many seats, and who is an Owner?
- [ ] Expected users per day and at peak?
- [ ] Do users sign in? Per-user limits are easy to get around without it.
- [ ] Where will it be hosted, and is there a hosting budget?
- [ ] Which model? Decide after comparing quality and cost.
- [ ] Are conversations stored, for how long, and what are users told?
- [ ] Deadline?
