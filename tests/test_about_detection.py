"""Only greetings and "what is this?" questions get the canned introduction. Real questions are searched."""
import types

import pytest

from thrive_chatbot import data, search

ABOUT = [
    "hi", "Hello!", "hey there", "help", "Help me", "what is thrive?", "What is the THRIVE library?",
    "what is this", "how do I use this", "How does this work?", "how to use this tool", "what can you do",
    "who are you", "  HI  ",
]
REAL_QUESTIONS = [
    "help for homeless veterans",
    "Help seniors with transportation",
    "how do I find affordable housing",
    "how does this affect rent",
    "how does eviction affect health?",
    "hey, any research on eviction?",
    "how to use telehealth in rural areas",
    "hi, I need housing resources",
    "what can you tell me about food insecurity",
    "what is thrive doing about housing",
]


@pytest.mark.parametrize("query", ABOUT)
def test_greetings_and_about_questions_are_about(query):
    assert search.is_about_query(query)


@pytest.mark.parametrize("query", REAL_QUESTIONS)
def test_real_questions_are_not_about(query):
    assert not search.is_about_query(query)


def test_search_runs_for_a_real_question_that_starts_like_a_greeting(monkeypatch):
    fake = types.SimpleNamespace(embed_query=lambda q: [1.0], embed_documents=lambda t: [[1.0] for _ in t])
    monkeypatch.setattr(search, "get_embeddings", lambda: fake)
    arts = data.parse_csv_text(
        "Link,Title,Authors,MainIdea,Problems,Solutions,THRIVE,Implement\n"
        "http://x,Veterans Housing,A,Housing help for homeless veterans,,,Livability,\n"
    )

    class Store:
        def similarity_search_with_score(self, query, k):
            return [(types.SimpleNamespace(metadata={}, id=arts[0].id), 0.2)]

    res = search.Searcher(arts, store=Store()).search("help for homeless veterans")
    assert res.status == "ok" and res.hits[0].article.title == "Veterans Housing"
    assert search.Searcher(arts, store=Store()).search("hi").status == "about"
