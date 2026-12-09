# Plan: THRIVE chatbot v2

Last updated: 2026-12-09. Status: iterations 1 to 4 (fixes to the existing code) are built; fix 1 is pushed and
in review, fixes 2 to 4 are local only. Iterations 5 to 10 are not started, so no v2 conversation feature exists yet.

## Goal

A chatbot that holds a conversation about the THRIVE literature review, including follow-up questions,
and answers only from the library with links to its sources.

## Decided

- v2 extends and fixes the existing code. It is not a rewrite.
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

Fix what exists first, then add conversation.

| # | Branch | Work | Done when |
|---|---|---|---|
| 1 | `fix/keyword-matches` | Keyword-only matches are dropped when no area filter is selected (`search.py`) | A test shows a strong keyword match is returned; off-topic queries still get no match |
| 2 | `fix/title-lookup` | Match search results to articles by ID, not title (`search.py`) | Both articles of a same-titled pair can be returned |
| 3 | `fix/about-detection` | Real questions starting with "help" or "how do I" get the canned introduction | Those questions are searched; greetings still get the introduction |
| 4 | `fix/cache-validation` | A successful but invalid download can overwrite the cached sheet (`data.py`) | Download is validated before saving; tested |
| 5 | `fix/evaluation` | Off-topic results with a warning count as a pass; ranking position is not measured | Stricter score and rank recorded as a new baseline |
| 6 | `docs/conversation-design` | Design note: how follow-ups drive search, hosting, sign-in, cost per conversation | Design approved |
| 7 | `feat/conversation` | Extend `answer.py` to use conversation history and follow-ups; test in the terminal | Multi-turn tests pass; off-library questions are declined |
| 8 | `feat/limits` | Usage limits, budget stop, API error handling | Each limit has a test |
| 9 | `feat/chat-page` | Turn the search page in `app.py` into a chat page, with feedback | Reviewer can hold a conversation in the browser |
| 10 | `feat/deploy` | Hosting, secrets, monitoring | Nonprofit can use it |

**Baseline** (run by the maintainer on 2026-12-07, before any fix): 22 tests passed; evaluation
recall@5 15/15, correct "no match" 3/3. These do not cover the problems in iterations 1-4.

The CI workflow and review guide are merged into local `main` (not yet pushed).

**Progress (9 Dec):**

- Iteration 1, `fix/keyword-matches`: pushed, awaiting review.
- Iteration 2, `fix/title-lookup`: built, not pushed. Cut from iteration 1.
- Iteration 3, `fix/about-detection`: built, not pushed, **on hold** (keep, delete or redo is undecided). Cut from iteration 2.
- Iteration 4, `fix/cache-validation`: built, not pushed, awaiting review. Cut from `main`, not stacked, because it only changes `data.py`.

Iterations 1 to 3 are stacked because they all change `search.py`. Each fix has an entry in
`docs/fix-log/THRIVE_fix_log.pdf` (on `docs/fix-log`). Not yet run after the fixes: the model-based tests,
`scripts/eval.py`, and CI on the fork.

## Open decisions

- [ ] Which Claude plan does the nonprofit have, how many seats, and who is an Owner?
- [ ] Expected users per day and at peak?
- [ ] Do users sign in? Per-user limits are easy to get around without it.
- [ ] Where will it be hosted, and is there a hosting budget?
- [ ] Which model? Decide after comparing quality and cost.
- [ ] Are conversations stored, for how long, and what are users told?
- [ ] Deadline?
