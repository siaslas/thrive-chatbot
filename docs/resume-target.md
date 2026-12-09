# Resume target: the "10 out of 10" project section

Purpose: a standing reference. The project is built to be a good product for the nonprofit **and** a strong
entry for the maintainer's software-engineering resume. At the end of each iteration, re-read this file, update the
tracker below, and say which numbers can now be measured and which work would unlock the next ones.

## Rules

- Every number below is a **placeholder** until it is measured. Never put a placeholder on a resume.
- Say how each number was measured (eval set size, date range, how users were counted).
- Do not store or publish personal data to get a metric. Use aggregate counts. What is stored is still an open
  decision in `PLAN.md`.
- Product quality comes first. A metric is a by-product of a good feature, not a reason to add one.

## The target section (illustrative numbers)

**THRIVE Central Florida Policy Library Chatbot** | *Python, Claude API, Chroma, BM25, Streamlit, pytest, GitHub
Actions, Docker* | [live link] + [repo]

- Built a conversational assistant over a 451-article policy library for a Central Florida nonprofit. It was used by
  **[240] people in its first [8] weeks**, with **[1,900] conversations** and a **[78%]** thumbs-up rate.
- Designed hybrid retrieval (embeddings plus BM25 with reciprocal rank fusion) and a **[60]-query** evaluation set.
  Raised recall@5 from **[0.80] to [0.93]** and kept off-library refusals at **[97%]** accuracy, so answers are
  grounded in the library with source links.
- Found and fixed **[5]** silent retrieval bugs, such as dropped keyword matches and same-titled articles collapsing
  into one. Each fix is a single reviewed branch with a regression test that fails without it.
- Implemented server-side per-user rate limits, token caps and an app-wide budget stop. This held cost to
  **~$[0.02] per conversation** and **$[X] per month**, with the paid API never called in **[180+]** tests.
- Shipped with CI, secrets handling and monitoring. P95 reply latency is **[3.1 s]**, and uptime was **[99.5%]**
  over **[8]** weeks.

## Tracker (update at the end of each iteration)

| Claim | What unlocks it | Iteration | Status |
|---|---|---|---|
| 451 articles, hybrid retrieval (embeddings + BM25 + rank fusion) | Already true | v1 | True now |
| Bugs found and fixed, each with a regression test | Fixes 1 to 4 built; 5 planned | 1 to 5 | 4 built (fix 1 pushed; 2 to 4 local only, not yet reviewed) |
| Evaluation set size, recall@5 before and after | Stricter eval, bigger query set, new baseline | 5 | Baseline 15/15 on a small set; to be redone |
| Off-library refusal accuracy | Off-library questions scored in the eval | 5 and 7 | Not started (3 no-match cases today) |
| Multi-turn conversation grounded in sources | `answer.py` extended with history | 7 | Not started |
| Per-user limits, token caps, budget stop | Limits with a test each | 8 | Not started |
| Cost per conversation and per month | Token use logged per request | 8 | Not started |
| Thumbs-up rate | Feedback control in the chat page | 9 | Not started |
| Users, conversations | Real users on a deployed app | 10 | Not started |
| Latency (P95) and uptime | Timing logged, basic monitoring | 10 | Not started |
| Tests that never call the paid API | Fake model in all tests | 7 and 8 | True for tests so far (fix 4 uses a fake download) |

## What is true to put on a resume today

- Extended a hybrid retrieval chatbot (embedding search plus BM25 with rank fusion) over a 451-article public policy
  library for a nonprofit, and wrote the v2 plan for a Claude-powered conversational interface.
- Diagnosed and fixed four bugs: keyword matches silently dropped, same-titled articles collapsed into one, real
  questions answered with a canned intro, and a bad download overwriting the cached sheet so the app could not start.
- Added regression tests that fail without each fix, using fake embedding stores so CI never calls a paid API or
  downloads a model. Worked in reviewed single-fix branches with a written fix log.

(Use "Built" instead of "Extended" only if the maintainer wrote v1; the upstream repo belongs to `carlosdjusino`.)

## Check at the end of every iteration

1. Which tracker rows changed? Update them.
2. Which number is now measurable? Record how it was measured and the date.
3. What is the next unlock, and does it also improve the product? If not, defer it.
4. Does anything in the live resume text now need to change?
