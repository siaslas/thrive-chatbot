"""Search logic with a fake vector store and fake embeddings, so no model download is needed.

The fake store ranks articles by scores we choose, which lets us put an article exactly where we want
in the meaning ranking and check what the final results do with it.
"""
import types

import pytest

from thrive_chatbot import data, search

HEADER = "Link,Title,Authors,MainIdea,Problems,Solutions,THRIVE,Implement"
TARGET = "Senior Cohousing Programs"


def _articles(n_filler: int = 25):
    rows = [f"http://t,{TARGET},A,Shared housing for older adults,,,Community&Social,"]
    rows += [f"http://f{i},Filler article {i},A,General topic number {i},,,Education," for i in range(n_filler)]
    return data.parse_csv_text(HEADER + "\n" + "\n".join(rows) + "\n")


class FakeStore:
    """similarity_search_with_score(query, k) over a fixed {title: similarity} map, best first."""

    def __init__(self, sims: dict[str, float]):
        self.sims = sims

    def similarity_search_with_score(self, query, k):
        ranked = sorted(self.sims.items(), key=lambda kv: kv[1], reverse=True)[:k]
        docs = [(types.SimpleNamespace(metadata={"title": t}, id=None), 1.0 - s) for t, s in ranked]
        return docs


@pytest.fixture(autouse=True)
def fake_embeddings(monkeypatch):
    fake = types.SimpleNamespace(
        embed_query=lambda q: [1.0], embed_documents=lambda texts: [[1.0] for _ in texts]
    )
    monkeypatch.setattr(search, "get_embeddings", lambda: fake)


def _searcher(target_sim: float):
    arts = _articles()
    sims = {a.title: 0.5 for a in arts}  # 25 fillers all rank above the target by meaning
    sims[TARGET] = target_sim
    return search.Searcher(arts, store=FakeStore(sims))


def test_strong_keyword_match_outside_top_20_by_meaning_is_returned():
    res = _searcher(target_sim=0.35).search("cohousing")
    assert res.status == "ok"
    assert any(h.article.title == TARGET for h in res.hits)


def test_keyword_match_with_no_meaning_similarity_is_still_dropped():
    # Same keyword rank, but the article is unrelated by meaning (below 60% of the minimum score).
    res = _searcher(target_sim=0.05).search("cohousing")
    assert all(h.article.title != TARGET for h in res.hits)


def test_area_filter_still_returns_keyword_match():
    res = _searcher(target_sim=0.35).search("cohousing", categories=["Community & Social Connection"])
    assert [h.article.title for h in res.hits] == [TARGET]
