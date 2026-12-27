# Benchmark results (2026-12-27)

Each question was searched three ways with Exa (global, African scholarship, local news) and the merged list was ranked by citation-equity. "African" means the result is hosted on an African journal, university or news website listed in `sources.json`, or on a site with an African country domain. citation-equity columns count its top 15 results.

| Question | Country | Global search: African | citation-equity: African | Not in global search | Local news |
|---|---|---|---|---|---|
| The evolution of sign-out culture and recurring loss of student lives at Olabisi Onabanjo University, Ogun State (2015–2025) | Nigeria | 1/10 (10%) | 11/15 (73%) | 9 | 6 |
| Lassa fever outbreaks in Ondo State and the community response (2016–2024) | Nigeria | 1/10 (10%) | 10/14 (71%) | 8 | 8 |
| Reforms of the Almajiri education system in northern Nigeria (2010–2024) | Nigeria | 0/10 (0%) | 9/15 (60%) | 9 | 5 |
| Farmer-herder conflicts in Benue State and their effect on rural livelihoods (2015–2024) | Nigeria | 1/10 (10%) | 9/15 (60%) | 9 | 7 |
| ASUU strikes and their effect on academic calendars and graduation times in Nigerian public universities (2009–2023) | Nigeria | 0/10 (0%) | 9/15 (60%) | 9 | 6 |
| The Lagos State ban on commercial motorcycles (okada) and its effect on commuters and riders (2020–2024) | Nigeria | 0/10 (0%) | 11/15 (73%) | 11 | 6 |
| Sickle cell disease management in Nigerian teaching hospitals (2010–2025) | Nigeria | 0/10 (0%) | 9/15 (60%) | 9 | 6 |
| Mangrove loss and oil pollution in the Niger Delta (2005–2024) | Nigeria | 0/10 (0%) | 9/15 (60%) | 9 | 7 |
| Cassava processing and smallholder incomes in Ogun State (2010–2025) | Nigeria | 2/10 (20%) | 11/15 (73%) | 9 | 5 |
| Urban flooding in Accra and the state of drainage infrastructure (2010–2024) | Ghana | 0/10 (0%) | 10/14 (71%) | 9 | 4 |
| Illegal small-scale gold mining (galamsey) and river pollution in Ghana (2013–2024) | Ghana | 0/10 (0%) | 10/15 (67%) | 10 | 5 |
| The rollout of Kenya's competency-based curriculum and teachers' experiences (2017–2024) | Kenya | 0/10 (0%) | 8/15 (53%) | 8 | 4 |
| Community health workers in Liberia's Ebola response (2014–2018) | Liberia | 0/10 (0%) | 10/15 (67%) | 10 | 6 |
| The FeesMustFall student protests and their effect on South African universities (2015–2018) | South Africa | 0/10 (0%) | 12/14 (86%) | 10 | 6 |
| Road safety and injuries among boda boda motorcycle riders in Kampala (2012–2024) | Uganda | 0/10 (0%) | 7/11 (64%) | 6 | 2 |
| **All 15 questions** | | **5/150 (3%)** | **145/218 (67%)** | **135** | **83** |

Reproduce with `python benchmark/run_benchmark.py`. Results vary a little between runs as the web index changes.
