"""
Run every benchmark question through citation-equity and measure what the
global search alone would have shown, compared with citation-equity's list.

    python benchmark/run_benchmark.py            # all questions
    python benchmark/run_benchmark.py --only oou-sign-out lassa-ondo

Writes benchmark/results.md (a table) and benchmark/results.json (everything).
Needs EXA_API_KEY. Each question costs three Exa searches.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from citation_equity import Retriever, load_sources  # noqa: E402


def measure(ranked, by_pass, top):
    shown = ranked[:top]
    glob = by_pass.get("global", [])
    return {
        "global_african": sum(s.african for s in glob),
        "global_total": len(glob),
        "ce_african": sum(s.african for s in shown),
        "ce_total": len(shown),
        # results the global search never returned
        "only_outside_global": sum("global" not in s.found_by for s in shown),
        "local_news": sum("local_record" in s.found_by for s in shown),
    }


def pct(a, b):
    return f"{round(100 * a / b)}%" if b else "–"


def table(rows, top):
    out = [
        f"# Benchmark results ({date.today().isoformat()})",
        "",
        f"Each question was searched three ways with Exa (global, African scholarship, local news) and the merged list was ranked by citation-equity. "
        f"\"African\" means the result is hosted on an African journal, university or news website listed in `sources.json`, or on a site with an African country domain. "
        f"citation-equity columns count its top {top} results.",
        "",
        "| Question | Country | Global search: African | citation-equity: African | Not in global search | Local news |",
        "|---|---|---|---|---|---|",
    ]
    tg = ta = cg = ca = og = ln = 0
    for r in rows:
        m = r["metrics"]
        out.append(
            f"| {r['question']} ({r['from']}–{r['to']}) | {r['country']} | "
            f"{m['global_african']}/{m['global_total']} ({pct(m['global_african'], m['global_total'])}) | "
            f"{m['ce_african']}/{m['ce_total']} ({pct(m['ce_african'], m['ce_total'])}) | "
            f"{m['only_outside_global']} | {m['local_news']} |"
        )
        tg += m["global_total"]; ta += m["global_african"]
        cg += m["ce_total"]; ca += m["ce_african"]
        og += m["only_outside_global"]; ln += m["local_news"]
    out += [
        f"| **All {len(rows)} questions** | | **{ta}/{tg} ({pct(ta, tg)})** | **{ca}/{cg} ({pct(ca, cg)})** | **{og}** | **{ln}** |",
        "",
        "Reproduce with `python benchmark/run_benchmark.py`. Results vary a little between runs as the web index changes.",
    ]
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--only", nargs="*", help="question ids to run")
    p.add_argument("--top", type=int, default=15)
    p.add_argument("--per-pass", type=int, default=10)
    a = p.parse_args(argv)

    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    key = os.environ.get("EXA_API_KEY")
    if not key:
        sys.exit("Set EXA_API_KEY first.")

    from exa_py import Exa
    retriever = Retriever(Exa(key), load_sources(), a.per_pass)
    qs = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))["questions"]
    if a.only:
        qs = [q for q in qs if q["id"] in a.only]

    rows = []
    for i, q in enumerate(qs, 1):
        print(f"[{i}/{len(qs)}] {q['id']}", file=sys.stderr)
        ranked, by_pass = retriever.run(q["question"], q.get("from"), q.get("to"))
        rows.append({**q, "metrics": measure(ranked, by_pass, a.top),
                     "top": [asdict(s) for s in ranked[:a.top]]})

    (HERE / "results.md").write_text(table(rows, a.top), encoding="utf-8")
    (HERE / "results.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(table(rows, a.top))
    print("Saved benchmark/results.md and benchmark/results.json", file=sys.stderr)


if __name__ == "__main__":
    main()
