# Plan: THRIVE chatbot v2

Last updated: 2026-12-14. Status: iterations 1 to 5 (fixes to the existing code) are implemented. Iterations 6 to 10 are
not started, so no v2 conversation feature exists yet.

## Goal

A chatbot that holds a conversation about the THRIVE literature review, including follow-up questions,
and answers only from the library with links to its sources.

## Decided

- v2 extends and fixes the existing code. It is not a rewrite.
- Conversation with follow-ups is the defining feature.
- Use Claude, paid for through the nonprofit's Claude subscription.
- Limit usage per user to manage load and avoid running out of usage.
- One branch per major change, in iterations, each reviewed before the next.
- Cut each iteration from local `main`. Use `$assess-iteration` before Claude starts to decide whether independent
  tasks justify separate worktrees. Prefer sequential work in the existing directory when practical. Codex reviews
  the candidate after Claude stops editing, and the maintainer approves the merge.
- The first release to real users is the existing search (no Claude key), on the Thrive literature review site, to
  collect feedback. The Claude conversation follows. (Direction given 9 Dec; confirm with the team.)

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
| 11 | `feat/feedback-storage` | Log each search and its ratings (see Feedback data), add an overall feedback form, behind one storage interface: local file by default, Postgres (Supabase proposed) when hosted | Each search has an id; result ratings link to it; overall feedback is saved; tests pass with a fake store; no personal data stored |
| 12 | `feat/backend-api` | Python (FastAPI) backend around the existing search: search and feedback endpoints, CORS for the site, server-side rate limits, key and settings kept in the backend | Endpoints work and are tested locally; limits are enforced on the server |
| 13 | `feat/site-integration` | Fork `thrive-search` as a staging site; add the search page or button (placement decided) that calls the backend, with thumbs on each result and the overall feedback form; deploy the backend and the staging site | A tester can use it from a link without running any code, and their feedback appears in the store |
| 14 | `docs/submission-design` | Design note for contributor submissions: access levels, sign-in, review workflow, where submissions are stored, reviewer capacity and pending limits, a Status column on the live sheet | Design approved by the people who own the data |
| 15 | `feat/submissions` | Invite-only contributor accounts, a submission form that saves to a staging store, automatic checks, a way for reviewers to approve or send back (a Sheet view is fine to start), and a publish step; the chatbot loads only Published rows | Each access level and each check has a test; nothing reaches the live library without approval |

**Order (proposed 9 Dec).** Iterations 11 to 15 are added after 10 and not renumbered, so existing references stay valid.
The first release to real users is the existing search: iterations 1 to 5, then 11 to 13, then the conversation work
(6 to 10). Iteration 9 will build the chat interface inside the site from iteration 13, not in Streamlit; revisit it then.
Contributor submissions (14, 15) come after the pilot and need the data owners; they do not block it.

**Baseline** (run by the maintainer on 2026-12-07, before any fix): 22 tests passed; evaluation
recall@5 15/15, correct "no match" 3/3. These do not cover the problems in iterations 1-4.

**Progress (14 Dec):**

- Iteration 1, `fix/keyword-matches`: built and included in the fork's `main`.
- Iteration 2, `fix/title-lookup`: built and included in the fork's `main`. Cut from iteration 1.
- Iteration 3, `fix/about-detection`: built and included in the fork's `main`; **on hold** (keep, delete or redo is undecided). Cut from iteration 2.
- Iteration 4, `fix/cache-validation`: built and included in the fork's `main`. Cut from `main`, not stacked, because it only changes `data.py`.
- Iteration 5, `fix/evaluation`: implemented in the current code. See the new baseline below.

Iterations 1 to 3 are stacked because they all change `search.py`. The canonical fix log is the Markdown file at
`docs/fix-log/THRIVE_fix_log.md`. Keep it with the active change, on `main`, and in relevant pull requests; do not
maintain a separate documentation branch or worktree. Use Git history for commit, branch, review, and merge status.

**Tested after the fixes:** the maintainer ran the full suite and `scripts/eval.py` on fix branches 2, 3 and 4 on
9 December; all passed and matched the baseline. On 12 December, with all four fixes combined in a temporary copy
(Python 3.11.9, cached sheet): 61 tests passed, recall@5 15/15, correct "no match" 3/3. That score still counts
"Best pizza restaurant in Orlando" as a pass although it returns articles; iteration 5 corrects the evaluation score,
while changing the search behavior is separate work.

**New baseline (14 Dec, iteration 5, cached sheet, Python 3.11):** found the right
article 15/15, ranked first 15/15, mean reciprocal rank 1.00, correctly declined off-topic 2/3. The one failure is
"Best pizza restaurant in Orlando", which returns articles. The old score hid this. The search is not changed;
fixing it needs its own iteration.

## Next steps

1. Assess iteration 11, `feat/feedback-storage`, before implementation. The recommendation is one branch from local
   `main` in the existing working directory because search IDs, ratings, storage and tests share a data contract.
   Confirm the scope and acceptance criteria with the maintainer before Claude starts.
2. Continue with backend and site integration (iterations 12 to 13), then conversation work (6 to 10). Revisit the
   fix 3 decision during conversation design.

## Feedback data (proposed 9 Dec)

Goal: learn how useful the search is from real users, and keep every rating tied to the search that produced it.

- **Search** (one row per search, key `search_id`): time, anonymous session id, query, area filter, outcome (results,
  loosely related, no match, about), the article ids shown with their rank, app version. Unrated and no-match searches
  are logged too, so ratings can be counted against all searches and gaps in the library show up.
- **Result rating** (key `search_id` + article id): up or down, the result's rank, time, and a copy of the article
  title (ids of articles with no link change when their text is edited).
- **Overall feedback** (key `feedback_id`): session id, time, "Did you find what you were looking for?" (yes, partly,
  no) and an optional comment. It becomes one rating per conversation once iteration 7 exists.
- Every row has its own id. The same query typed twice is two searches, and the rating itself is never part of a key.
- No names, emails or IP addresses. Session ids are random and anonymous. Results are reported as aggregate counts.
- Storage sits behind one interface: the local file by default, and Postgres when hosted (Supabase proposed, 9 Dec). The
  data is relational (search, then ratings per result), SQL gives the rates by rank directly, and the same service can
  later provide sign-in for contributors (iteration 15). A Google Sheet is not the main store: the Sheets API limits
  writes per minute and cannot enforce one rating per search and article. An optional Sheet export can let the team
  read the data. Tests use a fake store.

## Literature review submissions (proposed 9 Dec)

Goal: let trusted organizations add literature reviews without overloading the internal reviewers. Submissions are
**not** open to the public. Searching and rating stay open to everyone, with no account.

| Access level | Who | Can do |
| --- | --- | --- |
| Reader | Anyone | Search, rate results, give overall feedback |
| Contributor | An invited member of a trusted organization | Submit reviews to the staging area; see their own submissions and their status |
| Reviewer | Internal member | Approve, reject or send back a submission with notes; a second reviewer checks submissions from new contributors |
| Admin | A few internal members | Invite and remove accounts, publish approved rows, set limits |

- **Flow:** Draft, Submitted, Needs changes, Approved, Published, Archived (from the Data Notes tab). Submissions go to a
  staging store, never straight into the live sheet. Approved rows are copied into the live library, and the chatbot
  loads only Published rows.
- **Preventing pile-ups:** invite-only accounts; a cap on pending submissions per contributor and on submissions per
  day, set from how many reviews the reviewers can handle in a week; automatic checks first (required fields filled,
  link opens, no duplicate link or title, sensible lengths) so reviewers only see complete submissions.
- **Safety:** submitted text is data, never instructions (it will end up in model prompts); a person approves every
  row, and any automatic or Claude-assisted check only flags; record who submitted, who approved and when.
- **Sign-in:** to decide in iteration 14, preferably an existing provider with an invite list (for example Google
  sign-in) rather than building passwords. The same accounts could later support per-user usage limits.

## Open decisions

- [ ] Fix 3 (`fix/about-detection`): keep, delete or redo? Suggested: keep for now and revisit in iteration 6. It
      saves a paid call per greeting; deleting it would not affect fixes 1 and 2.
- [ ] How should later fixes be sequenced into `upstream`, which has its own PRs #1 and #2? Ask its owner.
- [ ] Check the sheet: "Carbon inequality kills" and "Healthcare 3.0" may each be one article entered twice (no
      links, one field differs).
- [ ] Which Claude plan does the nonprofit have, how many seats, and who is an Owner?
- [ ] Expected users per day and at peak?
- [ ] Do users sign in? Per-user limits are easy to get around without it.
- [ ] Where will it be hosted, and is there a hosting budget?
- [ ] Which model? Decide after comparing quality and cost.
- [ ] Are conversations stored, for how long, and what are users told?
- [ ] Deadline?
- [ ] Is logging queries and ratings acceptable, and what disclaimer do users see?
- [ ] On the Thrive site, a button or a separate page for the chatbot?
- [ ] Which free host runs the backend, and who maintains it after this semester?
- [ ] Confirm Postgres on Supabase for feedback: who owns the account, and is the free plan enough? Free projects are
      paused after a week of low activity (a daily ping or the paid plan avoids it). See https://supabase.com/pricing.
- [ ] Contributor submissions: which trusted organizations are invited first, and how do contributors sign in?
- [ ] How many submissions can the reviewers handle per week? This sets the pending and daily limits.
- [ ] Which sheet is the source of truth for the live library and for new submissions (Live or Master), and who adds the
      Status column?
