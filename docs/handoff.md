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
| `fix/about-detection` | `1ebff20` | Fix 3: only whole-message greetings get the intro. Cut from fix 2. **On hold** | **No** |
| `docs/fix-log` | see `git log docs/fix-log` | Fix log (LaTeX and PDF), this note, a line in `AGENTS.md`. Cut from `main` | **No** |

The fix branches are stacked because they all change `search.py`.

To push (from Terminal on the Mac; `git push` is blocked in the Claude workspace):

    git push -u origin fix/title-lookup docs/fix-log

Add `fix/about-detection` once it is decided. After pushing, update the status lines in the fix log.

## What has been verified

- Before any fix: 22 tests passed and `scripts/eval.py` gave recall@5 15/15 and no-match 3/3 (run on the Mac).
- On `fix/title-lookup`: the 20 tests that need no model pass here; the new tests fail without each fix and pass with it.
- Your real `chroma_db` holds 451 ids that match the 451 article ids exactly.
- **Not run:** the model-based tests and `eval.py` after the fixes (the Claude workspace cannot download the
  embedding model). Expect 28 tests on `fix/title-lookup` (22 + 3 + 3) and the same evaluation scores.
- **Not checked:** the CI run on the fork's Actions tab.

## Open decisions

- Fix 3 (`fix/about-detection`): keep, delete, or redo. It was started before the maintainer asked to hold.
- How to get the work into `upstream`: PRs #1 and #2 are open; ask the owner how to sequence later fixes.
- Two articles may be one entry made twice (no links, one field differs): "Carbon inequality kills" and
  "Healthcare 3.0". Check the sheet.
- Claude access: which plan, seats and who is an Owner. Team plans (including nonprofit Team) include monthly API
  credits, pooled; the app needs a Claude Console API key, not a claude.ai login.
- Expected users per day and at peak; whether users sign in; hosting and budget; model choice; whether and how
  long conversations are stored; deadline.

## Next steps

1. Run the full tests and `scripts/eval.py` on `fix/title-lookup` on the Mac, check CI, and push.
2. Decide on fix 3. Then iteration 4 (`fix/cache-validation`) and 5 (`fix/evaluation`) in `PLAN.md`.
3. Design the conversation feature (iteration 6), then build it, then the usage limits.

## Working notes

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
