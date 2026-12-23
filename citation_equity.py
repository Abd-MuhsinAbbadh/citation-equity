"""
citation-equity: a retrieval layer for AI research assistants that ranks sources
by relevance to the question, never by citation count, and searches African
scholarship and local records alongside the global index.

Usage:
    python citation_equity.py "Sign-out culture at Olabisi Onabanjo University, Ogun State" --from 2015 --to 2025

Needs EXA_API_KEY in your environment or in a .env file.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent


# ── configuration ────────────────────────────────────────────────────────────

def load_sources(path: Path = HERE / "sources.json") -> dict[str, list[str]]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def domain_of(url: str) -> str:
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def matches(domain: str, domains: list[str]) -> bool:
    return any(domain == d or domain.endswith("." + d) for d in domains)


def clean(text: str | None) -> str:
    """Flatten page text into one readable line: no markdown headings, bullets or extra spaces."""
    if not text:
        return ""
    text = re.sub(r"(?m)^\s*(#+|[-*]|\.\.\.)\s*", " ", text)
    return re.sub(r"\s+", " ", text).strip(" .")


def title_key(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower().split("|")[0]).strip()


def iso_start(year: str | None) -> str | None:
    return f"{year}-01-01T00:00:00.000Z" if year else None


def iso_end(year: str | None) -> str | None:
    return f"{year}-12-31T23:59:59.999Z" if year else None


# ── data ─────────────────────────────────────────────────────────────────────

@dataclass
class Source:
    url: str
    title: str
    domain: str
    published: str | None
    snippet: str
    found_by: list[str] = field(default_factory=list)
    relevance: float = 0.0          # from the search engine's ranking, 0..1
    score: float = 0.0              # final score used to order the list
    why: list[str] = field(default_factory=list)
    african: bool = False


# ── retrieval ────────────────────────────────────────────────────────────────

class Retriever:
    """Runs several Exa searches for one question and merges the results."""

    def __init__(self, client, sources: dict[str, list[str]], per_pass: int = 10):
        self.exa = client
        self.sources = sources
        self.per_pass = per_pass

    def _search(self, query: str, **kw):
        contents = {"highlights": {"max_characters": 400}}
        if kw.pop("snapshot_as_of", None):
            contents["snapshot_as_of"] = kw["end_published_date"]
        kw = {k: v for k, v in kw.items() if v is not None}
        try:
            return self.exa.search(query, num_results=self.per_pass, contents=contents, **kw).results
        except Exception as e:
            # Snapshot lookback depends on the Exa plan; fall back to current pages instead of losing the search
            if "snapshot_as_of" in contents and ("snapshot" in str(e).lower() or "FEATURE_DISABLED" in str(e)):
                print("[info] Snapshots for that date aren't available on this Exa plan; using current pages.", file=sys.stderr)
                contents.pop("snapshot_as_of")
                return self.exa.search(query, num_results=self.per_pass, contents=contents, **kw).results
            raise

    def passes(self, question: str, start: str | None, end: str | None, snapshots: bool):
        dates = dict(start_published_date=iso_start(start), end_published_date=iso_end(end))
        return {
            # what a typical research assistant would see
            "global": dict(query=question, category="publication", **dates),
            # peer-reviewed and institutional work from African publishers and universities
            "african_scholarship": dict(query=question, include_domains=self.sources["african_scholarship"], **dates),
            # newspapers and wire services that record local events as they happened
            "local_record": dict(query=question, category="news", include_domains=self.sources["local_record"],
                                 snapshot_as_of=snapshots and bool(end), **dates),
        }

    def run(self, question: str, start: str | None = None, end: str | None = None,
            snapshots: bool = False) -> tuple[list[Source], dict[str, list[Source]]]:
        merged: dict[str, Source] = {}      # keyed by normalised title, so one paper found at two URLs counts once
        by_pass: dict[str, list[Source]] = {}
        african_domains = self.sources["african_scholarship"] + self.sources["local_record"]

        for name, kw in self.passes(question, start, end, snapshots).items():
            try:
                results = self._search(kw.pop("query"), **kw)
            except Exception as e:  # one failed pass should not stop the others
                print(f"[warn] {name} search failed: {e}", file=sys.stderr)
                results = []
            got = []
            n = max(len(results), 1)
            for rank, r in enumerate(results):
                # Exa may or may not return a score; rank position is always available
                rel = float(r.score) if getattr(r, "score", None) is not None else 1 - rank / n
                dom = domain_of(r.url)
                title = clean(r.title) or r.url
                key = title_key(title) or r.url
                african = matches(dom, african_domains) or dom.endswith((".ng", ".gh", ".ke", ".za", ".ug", ".tz", ".rw", ".sn"))
                s = merged.get(key)
                if s is None:
                    s = Source(url=r.url, title=title, domain=dom,
                               published=(r.published_date or "")[:10] or None,
                               snippet=clean((getattr(r, "highlights", None) or [""])[0]), african=african)
                    merged[key] = s
                elif african and not s.african:
                    # prefer the African publisher's page over a generic link such as doi.org
                    s.url, s.domain, s.african = r.url, dom, True
                if name not in s.found_by:
                    s.found_by.append(name)
                s.relevance = max(s.relevance, rel)
                # keep what this search itself returned, so the coverage line compares like with like
                got.append(Source(url=r.url, title=title, domain=dom, published=s.published,
                                  snippet=s.snippet, found_by=[name], relevance=rel, african=african))
            by_pass[name] = got

        return rank_sources(list(merged.values())), by_pass


# ── ranking: relevance first, citation count never ───────────────────────────

def rank_sources(items: list[Source], max_per_domain: int = 2) -> list[Source]:
    """
    score = relevance
          + 0.10 if more than one search found it (agreement between passes)
          - 0.15 for each earlier result from the same domain (keeps one site from dominating)
    No term rewards popularity or citation count.
    """
    for s in items:
        s.score = s.relevance
        s.why = [f"relevance {s.relevance:.2f}"]
        if len(set(s.found_by)) > 1:
            s.score += 0.10
            s.why.append("found by several searches")

    items.sort(key=lambda s: s.score, reverse=True)
    seen: dict[str, int] = {}
    out = []
    for s in items:
        k = seen.get(s.domain, 0)
        if k >= max_per_domain:
            continue
        if k:
            s.score -= 0.15 * k
            s.why.append("same site as a higher result")
        seen[s.domain] = k + 1
        out.append(s)
    out.sort(key=lambda s: s.score, reverse=True)
    return out


# ── reporting ────────────────────────────────────────────────────────────────

def share_african(items: list[Source]) -> str:
    if not items:
        return "0 of 0"
    a = sum(s.african for s in items)
    return f"{a} of {len(items)} ({round(100 * a / len(items))}%)"


def report(question: str, ranked: list[Source], by_pass: dict[str, list[Source]], top: int) -> str:
    lines = [f"# {question}", "",
             "## Coverage",
             f"- Global search alone: {share_african(by_pass.get('global', []))} results from African sources",
             f"- citation-equity (top {min(top, len(ranked))}): {share_african(ranked[:top])} results from African sources",
             "", "## Sources", ""]
    for i, s in enumerate(ranked[:top], 1):
        date = f" ({s.published})" if s.published else ""
        lines.append(f"{i}. [{s.title}]({s.url}){date}")
        lines.append(f"   {s.domain} · found by: {', '.join(s.found_by)} · score {s.score:.2f}")
        if s.snippet:
            lines.append(f"   > {s.snippet[:300]}{'…' if len(s.snippet) > 300 else ''}")
        lines.append("")
    return "\n".join(lines)


# ── command line ─────────────────────────────────────────────────────────────

def main(argv=None):
    p = argparse.ArgumentParser(description="Relevance-first research retrieval that includes African scholarship and local records.")
    p.add_argument("question")
    p.add_argument("--from", dest="start", help="earliest publication year, e.g. 2002")
    p.add_argument("--to", dest="end", help="latest publication year, e.g. 2017")
    p.add_argument("--top", type=int, default=15, help="how many sources to show")
    p.add_argument("--per-pass", type=int, default=10, help="results requested from each search")
    p.add_argument("--snapshots", action="store_true", help="read local-record pages as they were at the end year (Exa snapshots)")
    p.add_argument("--json", help="also save the full results to this JSON file")
    p.add_argument("--out", help="also save the report to this Markdown file, e.g. examples/my-topic.md")
    a = p.parse_args(argv)

    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    key = os.environ.get("EXA_API_KEY")
    if not key:
        sys.exit("Set EXA_API_KEY in your environment or a .env file (see .env.example).")

    from exa_py import Exa
    ranked, by_pass = Retriever(Exa(key), load_sources(), a.per_pass).run(a.question, a.start, a.end, a.snapshots)
    text = report(a.question, ranked, by_pass, a.top)
    if a.start or a.end:
        text = text.replace("\n\n## Coverage", f"\n\nPublication period: {a.start or 'any'} to {a.end or 'any'}\n\n## Coverage", 1)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n", encoding="utf-8")
        print(f"\nSaved to {a.out}", file=sys.stderr)

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"question": a.question, "from": a.start, "to": a.end,
                       "ranked": [asdict(s) for s in ranked],
                       "global_only": [asdict(s) for s in by_pass.get("global", [])]}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
