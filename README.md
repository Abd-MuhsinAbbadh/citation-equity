# citation-equity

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

In the published run, none of the 10 results from the global search alone came from African journal, university or news websites. Some were African studies, but reached through generic doi.org links. In citation-equity's top 15, 12 did. They include six Nigerian newspaper reports from 2015 and 2016 on the deaths of OOU students, among them a student who died on his last day in school and the road accident that killed 11 OOU students. The global search returned none of these reports. The list also includes rarely cited studies on African Journals Online and in Nigerian university journals about sign-out practices, campus cultism and student conflict in Ogun State.

Full output: [`examples/oou-sign-out-2015-2025.md`](examples/oou-sign-out-2015-2025.md)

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

## The source lists

The domains live in [`sources.json`](sources.json), not in the code. They are a starting point. If you know a journal, repository or newspaper archive that should be there, add it in a pull request.

## Roadmap

- [x] Three-search retrieval with relevance-first ranking
- [x] Coverage line that measures African representation per question
- [x] Publication-period filter and Exa snapshots for historical questions
- [ ] A benchmark set of questions about African history, health and policy, scored against mainstream research assistants
- [ ] More source lists: Francophone and Lusophone African journals, national archives, university repositories
- [ ] Query expansion with local place names, Yoruba, Hausa and Igbo terms
- [ ] A small HTTP API so any research assistant can call it without Python
- [ ] Integration in SABABAT

## Contributing

Issues and pull requests are welcome, especially new sources and benchmark questions where today's research assistants fail.

## License

MIT
