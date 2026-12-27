# citation-equity

[![tests](https://github.com/Abd-MuhsinAbbadh/citation-equity/actions/workflows/tests.yml/badge.svg)](https://github.com/Abd-MuhsinAbbadh/citation-equity/actions/workflows/tests.yml)

**A retrieval layer for AI research assistants that ranks sources by relevance, never by citation count, so African scholarship and local historical records actually show up.**

Built on [Exa](https://exa.ai). MIT licensed. Maintained by the team behind [SABABAT](https://sababat.com), an AI research platform used by more than 20,000 researchers.

---

## The problem

Most AI research assistants find sources the same way: they search a handful of large academic indexes and favour the papers that are cited most. That choice has a cost.

- **Citation count measures popularity, not relevance.** Work published in Western journals is cited more, so it wins, even when an African study answers the question better.
- **African journals are thinly indexed.** Peer-reviewed work on African Journals Online, in university repositories and in regional journals often never reaches the big indexes at all.
- **Local history disappears.** Ask a research assistant about the evolution of sign-out culture and the recurring loss of student lives at Olabisi Onabanjo University, Ogun State, between 2015 and 2025, and you get very little. The record exists in Nigerian newspapers, campus reports, regional journals, theses and old web pages, not in the indexes these tools search.

A student writing about their own campus, a historian working on a West African event, or a public-health researcher studying a Nigerian hospital all hit the same wall.

## What citation-equity does

For every question it runs three searches with Exa and merges them:

| Search | What it covers |
|---|---|
| `global` | What a typical research assistant would see: publications from the open web index |
| `african_scholarship` | African Journals Online, Sabinet, SciELO South Africa, CODESRIA and African university repositories |
| `local_record` | Nigerian and African newspapers that recorded events as they happened |

Then it ranks the merged list with a formula you can read in one place ([`rank_sources`](citation_equity.py)):

- **Relevance to the question** is the main signal.
- **Agreement:** a source found by more than one search gets a small boost.
- **Diversity:** after two results from the same site, more are dropped, so one website can't fill the list.
- **Citation count is never used.**

You can limit results to a publication period (`--from 2015 --to 2025`). With `--snapshots`, the local-record pages are read as they were at the end of that period, using Exa's snapshots, which matters for news pages that have since changed or disappeared. How far back snapshots go depends on your Exa plan; if a date is out of range, citation-equity uses the current pages instead.

Every run prints a **coverage line**: the share of results from African sources in the global search alone, compared with citation-equity's list. That makes the bias measurable for any question.

## Example: sign-out culture at OOU, 2015–2025

Question: *The evolution of sign-out culture and recurring loss of student lives at Olabisi Onabanjo University, Ogun State*, limited to work published between 2015 and 2025.

Global search alone returned no results from African journal, university or news websites. Some were African studies, but reached through generic doi.org links. citation-equity's list adds six Nigerian newspaper reports from 2015 and 2016 on the deaths of OOU students, among them a student who died on his last day in school and the road accident that killed 11 OOU students. The global search returned none of these reports. It also adds rarely cited studies on African Journals Online and in Nigerian university journals about sign-out practices, campus cultism and student conflict in Ogun State.

Full output: [`examples/oou-sign-out-2015-2025.md`](examples/oou-sign-out-2015-2025.md)

## Benchmark

One question proves little, so citation-equity ships with a benchmark: [15 questions](benchmark/questions.json) about specific places, periods and events in Nigeria, Ghana, Kenya, Liberia, South Africa and Uganda, from Lassa fever in Ondo State to galamsey in Ghana and FeesMustFall.

For each question it records how many results from the global search alone come from African journal, university or news websites, how many of citation-equity's top 15 do, and how many of those the global search never returned.

```bash
python benchmark/run_benchmark.py
```

**Latest run (27 December 2026):**

| | Results from African journal, university or news websites |
|---|---|
| Global search alone | 5 of 150 (3%) |
| citation-equity | 145 of 218 (67%) |

135 of citation-equity's results were never returned by the global search, and 83 came from the local news search. Full table: [`benchmark/results.md`](benchmark/results.md).

**What this does and doesn't show.** The benchmark measures where results come from, not whether each one is the best answer to the question. Part of the increase comes by design, because two of the three searches target African sources. The next step is human relevance ratings for every result, so the benchmark scores quality as well as coverage. Know a question research tools get wrong? [Add it.](CONTRIBUTING.md#2-add-a-benchmark-question)

## Quick start

```bash
git clone https://github.com/Abd-MuhsinAbbadh/citation-equity.git
cd citation-equity
pip install -r requirements.txt
cp .env.example .env        # then put your Exa API key in .env
python citation_equity.py "The evolution of sign-out culture and recurring loss of student lives at Olabisi Onabanjo University, Ogun State" --from 2015 --to 2025 --snapshots --out examples/oou-sign-out-2015-2025.md
```

Save the full results as JSON:

```bash
python citation_equity.py "Maternal health service use in rural Ogun State" --json results.json
```

## Use it in your own research assistant

```python
from exa_py import Exa
from citation_equity import Retriever, load_sources

retriever = Retriever(Exa("YOUR_EXA_KEY"), load_sources())
ranked, by_search = retriever.run("Sign-out culture at Olabisi Onabanjo University", start="2015", end="2025")

for s in ranked[:10]:
    print(s.score, s.title, s.url)
```

Each result carries its URL, title, domain, publication date, a highlight, which searches found it, and the reasons behind its score, so your tool can show its work.

## Tests

```bash
pip install pytest
pytest -q
```

The tests use a fake search client, so they need no API key. They check that the ranking has no citation term, that one paper found at two links counts once, that one website can't fill the list, that global platforms like ResearchGate aren't counted as African, and that a snapshot limit on your Exa plan doesn't lose the news search. They run automatically on every push.

## The source lists

The domains live in [`sources.json`](sources.json), not in the code. They are a starting point. If you know a journal, repository or newspaper archive that should be there, add it in a pull request.

## Roadmap

- [x] Three-search retrieval with relevance-first ranking
- [x] Coverage line that measures African representation per question
- [x] Publication-period filter and Exa snapshots for historical questions
- [x] A benchmark of 15 questions across six African countries
- [ ] Human relevance ratings for every benchmark result
- [ ] Score the same benchmark against mainstream research assistants
- [ ] More source lists: Francophone and Lusophone African journals, national archives, university repositories
- [ ] Query expansion with local place names, Yoruba, Hausa and Igbo terms
- [ ] A small HTTP API so any research assistant can call it without Python
- [ ] Integration in SABABAT

## Contributing

Issues and pull requests are welcome, especially new sources and benchmark questions where today's research assistants fail. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
