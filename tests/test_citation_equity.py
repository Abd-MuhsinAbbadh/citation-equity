"""Tests run with a fake search client, so they need no API key and no network."""

import sys
from pathlib import Path
from types import SimpleNamespace as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import citation_equity as ce  # noqa: E402


def result(url, title, score=None, date=None, highlight=None):
    return R(url=url, title=title, score=score, published_date=date,
             highlights=[highlight] if highlight else None)


class FakeExa:
    """Returns canned results depending on which of the three searches is asked for."""

    def __init__(self, global_=(), african=(), local=(), snapshot_error=False):
        self.global_, self.african, self.local = list(global_), list(african), list(local)
        self.snapshot_error = snapshot_error
        self.calls = []

    def search(self, query, **kw):
        self.calls.append(kw)
        if kw.get("category") == "news":
            if self.snapshot_error and "snapshot_as_of" in kw["contents"]:
                raise RuntimeError("403 Exa Snapshot lookback FEATURE_DISABLED")
            return R(results=self.local)
        if "include_domains" in kw:
            return R(results=self.african)
        return R(results=self.global_)


def run(fake, **kw):
    return ce.Retriever(fake, ce.load_sources(), per_pass=10).run("question", **kw)


def test_ranking_has_no_citation_term():
    src = Path(ce.__file__).read_text(encoding="utf-8")
    body = src[src.index("def rank_sources"):src.index("# ── reporting")]
    assert "citation" not in body.split('"""')[2].lower()


def test_same_paper_at_two_urls_is_merged_and_prefers_african_page():
    fake = FakeExa(
        global_=[result("https://doi.org/10.4314/x", "Secret Cults in Higher Education")],
        african=[result("https://www.ajol.info/x", "Secret Cults in Higher Education | African Research Review")],
    )
    ranked, _ = run(fake)
    assert len(ranked) == 1
    assert ranked[0].domain == "ajol.info"
    assert ranked[0].african
    assert set(ranked[0].found_by) == {"global", "african_scholarship"}


def test_agreement_between_searches_adds_a_bonus():
    fake = FakeExa(
        global_=[result("https://a.org/1", "Paper A", score=0.5)],
        african=[result("https://www.ajol.info/1", "Paper A", score=0.5)],
    )
    ranked, _ = run(fake)
    assert abs(ranked[0].score - 0.6) < 1e-9


def test_one_site_cannot_fill_the_list():
    fake = FakeExa(african=[result(f"https://www.ajol.info/{i}", f"Paper {i}", score=1 - i / 10) for i in range(5)])
    ranked, _ = run(fake)
    assert sum(s.domain == "ajol.info" for s in ranked) == 2


def test_global_coverage_counts_only_what_global_returned():
    fake = FakeExa(
        global_=[result("https://doi.org/1", "Same paper")],
        african=[result("https://www.ajol.info/1", "Same paper")],
    )
    _, by_pass = run(fake)
    assert [s.african for s in by_pass["global"]] == [False]


def test_researchgate_is_not_counted_as_african():
    fake = FakeExa(african=[result("https://www.researchgate.net/p/1", "Some paper")])
    ranked, _ = run(fake)
    assert not ranked[0].african


def test_snapshot_limit_falls_back_to_current_pages():
    fake = FakeExa(local=[result("https://punchng.com/story", "Local story")], snapshot_error=True)
    ranked, by_pass = run(fake, start="2015", end="2016", snapshots=True)
    assert [s.domain for s in by_pass["local_record"]] == ["punchng.com"]


def test_one_failing_search_does_not_stop_the_others():
    class Broken(FakeExa):
        def search(self, query, **kw):
            if "include_domains" in kw and kw.get("category") != "news":
                raise RuntimeError("down")
            return super().search(query, **kw)

    ranked, by_pass = run(Broken(global_=[result("https://a.org/1", "A")]))
    assert by_pass["african_scholarship"] == []
    assert len(ranked) == 1


def test_dates_are_sent_as_full_year_range():
    fake = FakeExa()
    run(fake, start="2015", end="2025")
    assert fake.calls[0]["start_published_date"] == "2015-01-01T00:00:00.000Z"
    assert fake.calls[0]["end_published_date"] == "2025-12-31T23:59:59.999Z"


def test_clean_removes_markdown_noise():
    assert ce.clean("# Title\n\n- point one\n\n...more   text") == "Title point one more text"
