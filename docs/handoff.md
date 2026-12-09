# Handoff note

Written 9 December 2026. For a new chat or a new person picking this up. Read `AGENTS.md`, `PLAN.md` and this
file, then see "Next steps". The fix log (`docs/fix-log/THRIVE_fix_log.pdf`) explains each fix in detail.

## What this project is

A search tool over the THRIVE Central Florida literature review (a public Google Sheet, about 451 articles),
being extended into a chatbot that holds a conversation with follow-up questions. v2 **extends and fixes the
existing code**; it is not a rewrite. Claude will be used for the conversation, paid through the nonprofit's
Claude plan. Per-user usage limits are required. Work is done one fix per branch, in iterations, with a
review between each. The maintainer likes each fix explained before moving on.

## Where the Git work stands

Remotes: `origin` = the fork `siaslas/thrive-chatbot`; `upstream` = `carlosdjusino/thrive-chatbot` (cannot push).
On `upstream`, PR #1 (CI and review guide) and PR #2 (duplicate-ID fix) are open and **not merged**.

| Branch | Commit | Contents | Pushed to fork? |
|---|---|---|---|
| `main` | `b3081bc` | v1, duplicate-ID fix, `PLAN.md`, `AGENTS.md`, CI workflow, review guide | Yes |
| `fix/keyword-matches` | `7ef2d73` | Fix 1: score every article by meaning so keyword matches are not dropped | Yes |
| `fix/title-lookup` | `70e486a` | Fix 2: match results to articles by id, not title. Cut from fix 1 | **No** |
| `fix/about-detection` | `1ebff20` | Fix 3: only whole-message greetings get the intro. Cut from fix 2. Code, tests and fix-log entry done; **on hold** | **No** |
| `fix/cache-validation` | `f0b8718` | Fix 4: validate the downloaded sheet before saving it to the cache. Cut from `main`, not stacked (it only changes `data.py`) | **No** |
| `docs/fix-log` | see `git log docs/fix-log` (fix 3 log entry: `1418de1`; fix 4: `5365016`) | Fix log with entries for fixes 1 to 4 (LaTeX and PDF), this note, a line in `AGENTS.md`, `.gitignore` for `.DS_Store` and `.python-version`. Cut from `main` | **No** |

Fixes 1 to 3 are stacked because they all change `search.py`. Fix 4 is not: it is cut from `main`.

To push (from Terminal on the Mac; `git push` is blocked in the Claude workspace):

    git push -u origin fix/title-lookup fix/about-detection fix/cache-validation docs/fix-log

`fix/keyword-matches` is already on the fork. The fix branches are stacked, so `fix/about-detection` also
contains Fix 2's commits; pushing `fix/title-lookup` as well keeps Fix 2 reviewable on its own. Pushing is not
merging. After pushing, update the status lines in the fix log.

## What has been verified

- Before any fix: 22 tests passed and `scripts/eval.py` gave recall@5 15/15 and no-match 3/3 (run on the Mac).
- On `fix/title-lookup`: the 20 tests that need no model pass here; the new tests fail without each fix and pass with it.
- Your real `chroma_db` holds 451 ids that match the 451 article ids exactly.
- On `fix/about-detection` (run 9 Dec in a throwaway copy, Python 3.10, not the Mac): the 25 tests in
  `tests/test_about_detection.py` pass; the whole suite gave 45 passed, 8 skipped (the skipped ones need
  `data/cache/thrive.csv` and the model). All 25 fail against Fix 2's `search.py`, mostly because `is_about_query`
  did not exist there; the 10 real-question cases show the old bug.
- On `fix/cache-validation` (run 9 Dec in the Claude workspace, Python 3.10, not the Mac): `tests/test_data.py` gave 19 passed
  (8 new) and `tests/test_answer.py` 3 passed. 6 of the 8 new tests fail against `main`'s `data.py`; the other 2 are
  guards. `tests/test_search.py` was not run.
- **Run by the maintainer on the Mac, 9 Dec** (full suite and `scripts/eval.py`; reported by the maintainer): all tests
  passed on `fix/cache-validation` (30), `fix/title-lookup` (28) and `fix/about-detection` (53). The evaluation matched
  the baseline on each: recall@5 15/15, no-match 3/3. These runs were not repeated by Claude.
- **Not checked:** the CI run on the fork's Actions tab. The maintainer had not yet confirmed that anything was pushed.

## Open decisions

- Fix 3 (`fix/about-detection`): keep, delete, or redo. It was started before the maintainer asked to hold. It is
  built, tested and logged. Once Claude handles the conversation (iteration 7) the canned introduction may be
  unnecessary, but it saves a paid call per greeting and keeps the intro accurate. Suggested: keep it for now and
  revisit in iteration 6. Deleting it would not affect Fixes 1 and 2 (it is the top of the stack).
- How to get the work into `upstream`: PRs #1 and #2 are open; ask the owner how to sequence later fixes.
- Two articles may be one entry made twice (no links, one field differs): "Carbon inequality kills" and
  "Healthcare 3.0". Check the sheet.
- Claude access: which plan, seats and who is an Owner. Team plans (including nonprofit Team) include monthly API
  credits, pooled; the app needs a Claude Console API key, not a claude.ai login.
- Expected users per day and at peak; whether users sign in; hosting and budget; model choice; whether and how
  long conversations are stored; deadline.

## Next steps

(Each iteration: also update the tracker in `docs/resume-target.md`; see `AGENTS.md`.)

1. Push (command above), then check CI on the fork's Actions tab. The full tests and `scripts/eval.py` were already run
   on the Mac on 9 Dec (see above).
2. Decide on fix 3 (see above). Review fix 4 (`fix/cache-validation`, built). Then iteration 5 (`fix/evaluation`) in `PLAN.md`.
3. Design the conversation feature (iteration 6), then build it, then the usage limits.

## Working notes

- The repo is at `~/Desktop/thrive-chatbot` on the Mac and was on `docs/fix-log` at the end of the 9 Dec session. Read
  access needs the folder connected in the Claude desktop app. `PLAN.md` on `docs/fix-log` was updated 9 Dec with the status of
  iterations 1 to 4; each fix branch also carries its own progress line, so expect small conflicts when merging.

- Python 3.11. In the Claude workspace the real model cannot download, so tests use a fake store and fake
  embeddings (see `tests/test_keyword_matches.py`). A throwaway venv works: install pandas, requests, numpy,
  rank-bm25, pytest, python-dotenv, langchain-core, langchain-chroma, langchain-huggingface, chromadb.
- Commits use the maintainer's identity (`siaslas`) with the attribution lines in the session instructions.
- The Claude workspace reaches the Mac's project folder only while the Mac is awake and the Claude desktop app is
  open. A session attached to the GitHub fork does not need the Mac but only sees what has been pushed.
- GitHub is connected to Claude as `siaslas`; it can read branches and PRs and open PRs, but not do a normal push.

## Starting prompt for a new chat

> Read AGENTS.md, PLAN.md and docs/handoff.md in the project folder, then tell me where things stand and what
> you suggest doing next. Do not start any work until I say so.
