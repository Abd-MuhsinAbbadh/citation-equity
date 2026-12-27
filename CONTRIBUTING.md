# Contributing to citation-equity

Thank you for helping research tools see more of the world's scholarship. There are three easy ways to help, and none of them needs deep coding.

## 1. Add a source

Know an African journal, university repository or newspaper archive that's missing? Add its domain to [`sources.json`](sources.json):

- `african_scholarship`: peer-reviewed journals, journal platforms and university repositories based in Africa
- `local_record`: newspapers, broadcasters and news archives that report local events

Use the bare domain (`punchng.com`, not `https://www.punchng.com/`). Subdomains match automatically. Please add only sources that are based in Africa or publish African work as their main focus; global platforms such as ResearchGate don't belong in these lists.

## 2. Add a benchmark question

Found a question that research assistants answer badly? Add it to [`benchmark/questions.json`](benchmark/questions.json) with an `id`, the `country`, a publication period (`from`, `to`) and the `question`. Good questions are specific: a place, a period and an event or issue.

## 3. Improve the code

- Run the tests before you open a pull request: `pip install -r requirements.txt pytest`, then `pytest -q`. They use a fake search client, so no API key is needed.
- Keep the ranking readable. Any change to `rank_sources` should explain its effect in the docstring, and the ranking must never reward citation count or popularity.
- Add a test for any behaviour you change.

## Good first issues

- Sources for Francophone and Lusophone Africa
- Recognising African journals reached through doi.org links
- Query expansion with Yoruba, Hausa, Igbo, Swahili and other local terms
- A small HTTP API around `Retriever`

Open an issue if you're unsure about anything. We're happy to help.
