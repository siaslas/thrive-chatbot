# THRIVE Chatbot: Fix Log

Review notes, one entry per fix. Started 9 December 2026.

## How to read this log

Every entry has the same parts: the bug in one sentence, the problem, an example walked through stage by stage,
the fix, what it allows now, how it was tested, and what it does *not* change. Scores in the example tables are
**illustrative**: the embedding model could not be run while writing, so they show the shape of the problem and not
measured values.

**How a search works (background for every entry).**

1. The query is turned into a list of numbers (an embedding) and compared with every article's numbers. This is the
   *meaning search*; Chroma stores the numbers.
2. Separately, the main words of the query are scored against each article's text. This is the *keyword search*
   (BM25); it does not use Chroma.
3. The best 20 of each list are merged into one ranking. An article in both lists gets one entry with the points
   from both.
4. A *filter* keeps an article if its meaning score is at least 0.30, or if it is one of the top 3 keyword matches
   with a meaning score of at least 0.18.
5. The survivors are sorted, and the top 5 are shown.

**All four fixes together.** On 12 December 2026 they were combined in a temporary copy (Python 3.11.9, cached
sheet): 61 tests passed, recall@5 15/15 and no-match 3/3.

## Contents

1. [Fix 1: Keyword matches dropped](#fix-1-keyword-matches-dropped)
2. [Fix 2: Same-titled articles confused](#fix-2-same-titled-articles-confused)
3. [Fix 3: Real questions answered with the introduction](#fix-3-real-questions-answered-with-the-introduction)
4. [Fix 4: A bad download overwrites the cached sheet](#fix-4-a-bad-download-overwrites-the-cached-sheet)
5. [Fix 5: The evaluation score was too lenient](#fix-5-the-evaluation-score-was-too-lenient)
6. [Adding the next entry](#adding-the-next-entry)

---

## Fix 1: Keyword matches dropped

- **Branch:** `fix/keyword-matches`
- **Commit:** `952fd55`
- **Status:** Built; included in the fork's `main`

> **Bug in one sentence.** A strong keyword match was silently dropped if it ranked below 20th by meaning, because
> it had no meaning score and the filter counted it as 0.

### The problem

Without an area selected, the meaning search asked Chroma for only the top 20 articles. The filter (step 4 above)
then looked up each article's meaning score in that list. An article found by keywords but ranked below 20th by
meaning was not in the list, so it had *no* score, and the code treated that as 0. Zero fails both filter rules,
so the article disappeared even though its real score might have passed. When an area was selected the code
already scored every article, so the bug appeared only without an area filter.

### Example (illustrative)

Query: *"PRR law"*. The article *"Sentencing Repeat Offenders of Violent and Serious Crime in Florida (PRR)"* is
called X. Assume X has a meaning score of 0.34 and ranks 27th of 451, and ranks 1st by keywords because "PRR"
appears in its title and text.

| Stage | Before the fix | After the fix |
| --- | --- | --- |
| Meaning search | Top 20 only; X (27th) is not in the list | All 451 scored; X has 0.34 |
| Keyword search | X ranks 1st | Same |
| Merge | X is added from the keyword list | Same |
| Filter | No score found, counted as 0; fails both rules; **dropped** | Score 0.34 is at least 0.30; **kept** |
| Top 5 | Five general law articles | X lands in the top few |
| You see | No PRR article, and no sign it was missed | The PRR article with its matching sentence |

### The fix

One line in `search.py`: ask for a meaning score for every article. Rank fusion still uses only the top 20 of each
list.

```python
# before
fetch = len(self.articles) if categories else config.CANDIDATES
# after
fetch = len(self.articles)
```

### What it allows now

- A keyword match ranked below 20th by meaning is judged on its real meaning score.
- Exact names, acronyms and rare terms (which embeddings handle poorly) can reach the results.

### Tests

New file `tests/test_keyword_matches.py`, using a fake store so no model is needed:

1. A strong keyword match below 20th by meaning is returned (failed before the fix).
2. A keyword match unrelated by meaning is still dropped (the filter is not loosened).
3. A keyword match is still returned when an area is selected.

### Not changed, and still to verify

- The filter thresholds (0.30 and 0.18) are unchanged; tuning them needs real user questions.
- The result label can now say "keyword" for a match ranked beyond 20th by keywords (display only).
- The real-model tests and `scripts/eval.py` were not run while writing. On 9 December the maintainer ran the full
  suite and the evaluation on the Mac on the later branches that contain this fix (Fixes 2 and 3): all tests
  passed, 15/15 and 3/3.

---

## Fix 2: Same-titled articles confused

- **Branch:** `fix/title-lookup`
- **Commit:** `64fba81`
- **Status:** Built; included in the fork's `main`

> **Bug in one sentence.** Search matched results back to articles by title, so for the 14 titles shared by two
> articles, one article of each pair could never be shown.

### The problem

An earlier fix (the duplicate-ID fix) made the data loader keep two articles with the same title as separate
entries, each with its own ID, and all 451 are stored in Chroma. But when Chroma returned a match, `search.py`
found the article by comparing *titles* and took the first one. For a pair A and B with the same title, a match on
B was credited to A. B could never appear, and A could appear carrying a score that belonged to B.

### Example

Two different articles are both titled *"The Business of Childcare and Early Learning in Orange County"* (A and B,
with different links and summaries). Assume B is the better match for the query.

| Stage | Before the fix | After the fix |
| --- | --- | --- |
| Chroma returns | B (strong) and A (weaker) | Same |
| Match to article | Both results map to A, the first article with that title | B maps to B, A maps to A (by ID) |
| Scores | A holds one of the two scores; B has none | Each keeps its own |
| You see | A only; B is missing | Both, with B ranked higher |

### The fix

In `_semantic`, use the ID that Chroma returns with each result instead of searching by title.

```python
# before
art_id = next((i for i, a in self.articles.items()
               if a.title == doc.metadata["title"]), None)
if art_id:
    out.append((art_id, 1.0 - float(dist)))
# after
if doc.id in self.articles:
    out.append((doc.id, 1.0 - float(dist)))
```

An ID that is not in the article list (a stale index) is skipped, as an unknown title was before.

### What it allows now

- Both articles of a same-titled pair can be returned, each with its own score.
- The better-matching copy can rank first, even if it is the second one in the sheet.

### Tests

New file `tests/test_title_lookup.py`: both copies returned; each keeps its own score; the second copy can rank
first. All three failed before the fix. The fake store in `test_keyword_matches.py` now supplies IDs like the real
one.

### Checked before relying on it

- The pinned `langchain-chroma==1.1.0` returns the stored ID on each result.
- In the real `chroma_db`, all 451 stored IDs match the 451 article IDs exactly.

### Not changed, and still to verify

- Two pairs ("Carbon inequality kills" and "Healthcare 3.0") have no links and differ in one field each, so they
  may be one article entered twice. Both will now show up. That is a data question to check in the sheet, not a
  search bug.
- The real-model tests and `scripts/eval.py` were not run while writing. On 9 December the maintainer ran the full
  suite and the evaluation on this branch on the Mac: 28 tests passed, recall@5 15/15 and no-match 3/3.

---

## Fix 3: Real questions answered with the introduction

- **Branch:** `fix/about-detection`
- **Commit:** `440a014`
- **Status:** Built; included in the fork's `main`; **on hold** (keep, delete or redo is undecided)

> **Bug in one sentence.** Any message that merely *started* with "hi", "help" or "how do I" got the canned
> introduction instead of a search, so real questions such as "help for homeless veterans" were never searched.

### The problem

Before searching, `search.py` checks whether the message is a greeting or a "what is this?" question, and if so
returns one fixed introduction (`ABOUT_TEXT`) without touching the articles. The check only looked at the *start*
of the message, so a real question that began with one of those words was treated as a greeting. The word *help*
made it worse, because "help for…" is a natural way to ask for resources.

### Example

Query: *"help for homeless veterans"*.

| Stage | Before the fix | After the fix |
| --- | --- | --- |
| Greeting check | Message starts with "help"; **counted as a greeting** | The whole message must be a greeting; "help for homeless veterans" is not |
| Search | Never runs | Runs as normal |
| You see | The fixed introduction, no articles | The matching articles |

The same happened to "how do I find affordable housing", "hi, I need housing resources" and "how does eviction
affect health?".

### The fix

The pattern now has to match the *whole* message, and a small helper ignores case and punctuation first.

```python
def is_about_query(query: str) -> bool:
    plain = " ".join(re.sub(r"[^a-z0-9]+", " ", query.lower()).split())
    return bool(ABOUT_PATTERN.match(plain))

# in Searcher.search
if is_about_query(query):          # was: ABOUT_PATTERN.match(query)
    return SearchResult("about", [], ABOUT_TEXT)
```

The pattern ends with `$`, so "hi", "Hello!", "hey there", "Help me", "what is this", "how do I use this", "what
can you do" and "who are you" still get the introduction.

### What it allows now

- Questions that start like a greeting or a help request are searched.
- Plain greetings and "what is this?" questions still get the free, instant introduction.

### Tests

New file `tests/test_about_detection.py`, no model needed: 14 greeting and "about" phrasings must get the
introduction; 10 real questions must not; one end-to-end test checks that a real question is searched while "hi"
still returns the introduction. The 25 cases pass on this branch (run in a throwaway copy, Python 3.10) and all
fail against the previous `search.py`, mainly because `is_about_query` did not exist there; the 10 real-question
cases are the ones that show the old bug.

### Not changed, and still to verify

- The introduction text itself is unchanged.
- A greeting followed by a question, such as "hi, what is this?", is now searched and not answered with the
  introduction. That is a deliberate trade-off, not a bug.
- The real-model tests and `scripts/eval.py` were not run while writing. On 9 December the maintainer ran the full
  suite and the evaluation on this branch on the Mac: 53 tests passed, recall@5 15/15 and no-match 3/3.
- This fix is **on hold**. Once Claude handles the conversation (iteration 7) the shortcut may no longer be needed;
  the open question is whether to keep it, delete it or fold it into the conversation prompt.

---

## Fix 4: A bad download overwrites the cached sheet

- **Branch:** `fix/cache-validation`
- **Commit:** `f0b8718`
- **Status:** Built; included in the fork's `main`

> **Bug in one sentence.** A download that succeeded but was not the sheet (a Google sign-in page, an empty body,
> renamed headers) was saved over the cached copy before anyone checked it, so the app crashed on every start,
> even offline.

### The problem

The sheet lives in Google Sheets. The app downloads it as a CSV and keeps a saved copy in `data/cache/thrive.csv`
so it still works offline. `fetch_csv_text` in `data.py` saved the download as soon as the web request reported
success, and only read the text afterwards. It fell back to the saved copy only when the request itself failed (no
internet, an error status). A "successful" answer that is not your data (HTTP 200) went straight over the good
copy.

### Example

Someone turns off the sheet's public sharing. Google still answers 200, but with a "Sign in" web page instead of
rows. The numbers below were measured on a copy of the real cache, with the download faked, in a temporary folder
(the project's own cache was not touched).

| Stage | Before the fix | After the fix |
| --- | --- | --- |
| Download | Sign-in page, status 200 | Same |
| Saved copy | **Overwritten**: 538,076 characters become 68 | Kept: the page is checked first and rejected |
| Reading the sheet | Fails with `SheetFormatError` | Reads the saved copy; a warning is logged |
| Next start, offline | Fails again; the good copy is gone | Works from the saved copy |

The same happened with an empty body (the copy became 0 characters) and with renamed column headers (15
characters).

### The fix

The text is parsed *before* it is saved, and it must give at least one article. If the check or the download
fails, the saved copy is used and left alone; with no saved copy the error is raised and nothing is written.

```python
def check_sheet_text(csv_text):
    try:
        articles = parse_csv_text(csv_text)
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as err:
        raise SheetFormatError(...) from err
    if not articles:
        raise SheetFormatError("The downloaded sheet has no articles.")

# in fetch_csv_text, after raise_for_status()
check_sheet_text(resp.text)          # new: validate before saving
config.CACHE_PATH.write_text(resp.text, encoding="utf-8")
...
except (requests.RequestException, SheetFormatError) as err:   # was: RequestException
    if config.CACHE_PATH.exists():
        logger.warning("... using the cached copy.")
        return config.CACHE_PATH.read_text(encoding="utf-8")
    raise
```

### What it allows now

- A broken or changed sheet can no longer destroy the saved copy; the app keeps working from it.
- A first run with no saved copy and a bad download fails with a clear message and writes nothing.
- The reason for falling back is written to the log instead of being silent.

### Tests

Eight new test cases in `tests/test_data.py` (19 in that file now). They use a fake download and a temporary cache
folder, so there is no network and no paid API. Four invalid bodies (sign-in page, empty, renamed headers, headers
with no rows) must leave the saved copy unchanged and still load; an invalid download with no saved copy must
raise and write nothing; a warning must be logged. Two guard tests check behaviour that must not change: a valid
download is saved and returned, and a network error still falls back to the saved copy. Before the fix, 6 of the 8
fail (the two guards pass); after it, all 19 in the file pass. Together with `tests/test_answer.py`, 22 tests pass
(run in the Claude workspace, Python 3.10).

### Not changed, and still to verify

- A download that is valid but incomplete (for example cut off after 10 rows) still passes the check. Catching
  that would need a minimum-size rule, which this fix does not add.
- The write is not atomic; a crash mid-write could still leave a partial file.
- The fallback is only logged. The page does not tell users the sheet could not be refreshed, so a permanently
  renamed header would be easy to miss.
- The sheet text is now parsed twice on a refresh (once to check, once to load). It is small.
- An already damaged cache is not repaired; delete it and refresh once.
- `tests/test_search.py` and `scripts/eval.py` were not run while writing. On 9 December the maintainer ran the
  full suite and the evaluation on this branch on the Mac: 30 tests passed, recall@5 15/15 and no-match 3/3.

---

## Fix 5: The evaluation score was too lenient

- **Branch:** `fix/evaluation`
- **Commit:** not committed yet
- **Status:** Built; awaiting review

> **Bug in one sentence.** The evaluation script counted an off-topic question as correctly handled even when the
> bot returned articles for it, as long as the results carried a low-confidence warning, so the score looked
> better than the bot behaved.

### The problem

`scripts/eval.py` has two kinds of question. A **real question** has an answer in the library, and the bot should
find the right article ("found the right article"). An **off-topic question** (marked `NO_MATCH`) has no answer
in the library, and the bot should say "I couldn't find that" ("correctly declined"). The test passes when the
bot does the right thing, not when it finds something.

The old script passed an off-topic question if the bot declined **or** returned articles with a warning. Returning
articles for an off-topic question breaks the rule that answers come only from the library. It also measured only
whether the right article was somewhere in the top 5, not whether it came first.

### Example

| Question | Bot returned | Old score | New score |
|---|---|---|---|
| Best pizza restaurant in Orlando | Orlando employment and workforce articles, with a warning | Pass | **Fail** |
| What's the weather tomorrow? | "No match" | Pass | Pass |

### The fix

An off-topic question now passes only if the search status is `no_match`. The script also records the position of
the first correct article for each real question, and reports how many are ranked first and the mean reciprocal
rank (1.00 means always first, 0.50 means on average second). The scoring moved into a function, `score()`, so it
can be tested without the embedding model.

### What it allows now

- The score no longer hides off-topic questions that return articles.
- Ranking quality is visible, so a change that pushes the right article down shows up.

### Tests

Four new tests in `tests/test_eval.py`, using a fake search (no model, no network, no paid API): an off-topic
question with articles and a warning fails; an off-topic question that is declined passes; the rank is reported
and any expected fragment matches; a missing article fails with no rank.

### New baseline

With the cached sheet and the embedding model (Python 3.11), on `main` plus this change: found the right article
15/15, ranked first 15/15, mean reciprocal rank 1.00, correctly declined off-topic **2/3**. The one failure is
"Best pizza restaurant in Orlando", which is a real weakness the old score hid. Fixing it is not part of this
change.

### Not changed, and still to verify

- The search itself and its thresholds. The pizza question still returns articles.
- The 18 questions in `data/test_questions.csv` are few. All 15 real questions rank first, so the ranking
  measure cannot yet tell good from better.
- Only 3 off-topic questions exist; more would make the "declined" score more meaningful.

---

## Adding the next entry

Copy one of the entries above and fill in the same pieces, in the same order:

1. A heading `## Fix N: title`, then a list with the branch, commit and status.
2. A block quote with the bug in one sentence.
3. The problem, an example table, the fix, what it allows now, tests, and what is not changed.

Update the status line when a fix is reviewed, put on hold or dropped.
