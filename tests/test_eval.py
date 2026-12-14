"""The evaluation script must score honestly, using a fake search (no model, no paid API)."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace as NS

spec = importlib.util.spec_from_file_location(
    "eval_script", Path(__file__).resolve().parents[1] / "scripts" / "eval.py"
)
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)


def result(status, *titles, low=False):
    return NS(status=status, low_confidence=low, hits=[NS(article=NS(title=t)) for t in titles])


def run(rows, results):
    return ev.score(rows, lambda q: results[q])


def test_off_topic_with_articles_and_warning_fails():
    rows = [{"question": "pizza", "expected": "NO_MATCH"}]
    s = run(rows, {"pizza": result("ok", "Some Article", low=True)})
    assert s["declined"] == 0 and not s["results"][0]["ok"]


def test_off_topic_declined_passes():
    rows = [{"question": "pizza", "expected": "NO_MATCH"}]
    s = run(rows, {"pizza": result("no_match")})
    assert s["declined"] == 1 and s["results"][0]["ok"]


def test_rank_is_reported_and_matches_any_fragment():
    rows = [{"question": "q", "expected": "Alpha|Beta"}]
    s = run(rows, {"q": result("ok", "Other", "The beta report")})
    assert s["results"][0]["rank"] == 2
    assert s["found"] == 1 and s["found_top1"] == 0 and s["mrr"] == 0.5


def test_missing_article_is_a_fail_with_no_rank():
    rows = [{"question": "q", "expected": "Alpha"}]
    s = run(rows, {"q": result("ok", "Other")})
    assert s["results"][0]["rank"] is None and s["found"] == 0 and s["mrr"] == 0.0
