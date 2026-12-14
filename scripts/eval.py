"""Score the search against data/test_questions.csv.

Two kinds of question, two ways to pass:
- Real questions ("found the right article"): pass if an expected title fragment appears in the top 5
  results (recall@5). We also record its rank, so we can see whether the right article comes first.
- Off-topic questions, marked NO_MATCH ("correctly declined"): pass ONLY if the bot says it couldn't find
  anything. Returning articles with a low-confidence warning is a fail, because the bot should not pretend
  the library has an answer.

Run from the project root:  python scripts/eval.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def first_match_rank(expected: str, titles: list[str]) -> int | None:
    """1-based position of the first result whose title contains an expected fragment, else None."""
    wanted = [w.lower() for w in expected.split("|")]
    for rank, title in enumerate(titles, 1):
        if any(w in title.lower() for w in wanted):
            return rank
    return None


def score(rows: list[dict], search_fn) -> dict:
    """Run every question through search_fn and return the results and summary numbers."""
    results = []
    found = found_top1 = declined = 0
    positives = negatives = 0
    reciprocal_ranks = 0.0
    for row in rows:
        res = search_fn(row["question"])
        titles = [h.article.title for h in res.hits]
        if row["expected"] == "NO_MATCH":
            negatives += 1
            rank = None
            ok = res.status == "no_match"
            declined += ok
        else:
            positives += 1
            rank = first_match_rank(row["expected"], titles)
            ok = rank is not None
            found += ok
            found_top1 += rank == 1
            reciprocal_ranks += 1 / rank if rank else 0.0
        results.append({"question": row["question"], "ok": ok, "rank": rank, "res": res})
    return {
        "results": results,
        "found": found,
        "found_top1": found_top1,
        "positives": positives,
        "declined": declined,
        "negatives": negatives,
        "mrr": reciprocal_ranks / max(positives, 1),
    }


def main() -> int:
    from thrive_chatbot import data
    from thrive_chatbot.index import refresh_index
    from thrive_chatbot.search import Searcher

    articles = data.load_articles(refresh=False)
    refresh_index(articles)
    searcher = Searcher(articles)

    rows = list(csv.DictReader(open(ROOT / "data" / "test_questions.csv", encoding="utf-8")))
    summary = score(rows, searcher.search)
    for r in summary["results"]:
        res = r["res"]
        shown = res.status if res.status != "ok" else " / ".join(h.article.title[:45] for h in res.hits[:3])
        rank = f"rank {r['rank']}" if r["rank"] else ""
        print(f"{'PASS' if r['ok'] else 'FAIL'}  {r['question'][:55]:55}  {rank:7} -> {shown}")

    p, n = summary["positives"], summary["negatives"]
    print(f"\nFound the right article (recall@5): {summary['found']}/{p}")
    print(f"Right article ranked first:         {summary['found_top1']}/{p}")
    print(f"Mean reciprocal rank:               {summary['mrr']:.2f}")
    print(f"Correctly declined off-topic:       {summary['declined']}/{n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
