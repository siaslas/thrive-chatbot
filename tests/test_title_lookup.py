"""Two different articles can share a title. Search must keep them apart (match results by id)."""
import types

import pytest

from thrive_chatbot import data, search

HEADER = "Link,Title,Authors,MainIdea,Problems,Solutions,THRIVE,Implement"
SHARED = "The Business of Childcare"


def _articles():
    rows = [
        f"http://a,{SHARED},Author A,Costs for providers in Orange County,,,Economic Stability,",
        f"http://b,{SHARED},Author B,Staffing shortages in child care centers,,,Education,",
        "http://c,Unrelated article,Author C,Something else entirely,,,Livability,",
    ]
    return data.parse_csv_text(HEADER + "\n" + "\n".join(rows) + "\n")


class FakeStore:
    def __init__(self, scored):
        self.scored = scored

    def similarity_search_with_score(self, query, k):
        ranked = sorted(self.scored, key=lambda pair: pair[1], reverse=True)[:k]
        return [
            (types.SimpleNamespace(metadata={"title": a.title}, id=a.id), 1.0 - sim) for a, sim in ranked
        ]


@pytest.fixture(autouse=True)
def fake_embeddings(monkeypatch):
    fake = types.SimpleNamespace(
        embed_query=lambda q: [1.0], embed_documents=lambda texts: [[1.0] for _ in texts]
    )
    monkeypatch.setattr(search, "get_embeddings", lambda: fake)


def _search(sim_a: float, sim_b: float):
    arts = _articles()
    a, b, other = arts
    assert a.title == b.title and a.id != b.id  # the data loader keeps them separate
    store = FakeStore([(a, sim_a), (b, sim_b), (other, 0.1)])
    return a, b, search.Searcher(arts, store=store).search("childcare business costs")


def test_both_articles_with_the_same_title_can_be_returned():
    a, b, res = _search(0.8, 0.7)
    assert {h.article.id for h in res.hits} >= {a.id, b.id}


def test_each_article_keeps_its_own_similarity_score():
    a, b, res = _search(0.8, 0.6)
    by_id = {h.article.id: h for h in res.hits}
    assert by_id[a.id].similarity == pytest.approx(0.8)
    assert by_id[b.id].similarity == pytest.approx(0.6)


def test_second_copy_is_returned_even_when_it_is_the_better_match():
    a, b, res = _search(0.4, 0.9)
    assert res.hits[0].article.id == b.id
