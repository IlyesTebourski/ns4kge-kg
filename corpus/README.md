# Corpus selection

How the 217 articles of the NS4KGE V3 graph were selected (Section 4.1 of the paper).
An article enters the corpus if it proposes or evaluates a KGE model or an NS method on benchmarks.

```
436 survey references + 189 recent citing articles
  → title and abstract screening → 363 candidates
  → full texts available (241) + 12 frequently cited additions → 253 articles
  → full-text check C1–C5 → 217 included (31 unresolved, 5 excluded)
```

| Step | Input | Result | File |
|---|---|---|---|
| 1. References of four surveys (OpenAlex): three KGE surveys (Cao et al. 2024, Ge et al. 2024, Rossi et al. 2021) and one NS survey (Madushanka & Ichise 2024) | — | 436 distinct references | `screening_survey_references.csv` |
| 2. Recent articles: published in 2024–2026 and citing KBGAN, NSCaching, SANS or the NS survey (OpenAlex), minus already known articles | — | 189 articles | `screening_recent_citing.csv` |
| 3. Screening of titles and abstracts | 436 + 189 | 253 + 110 kept; with the initial base, 363 candidates | `decision` column of the two files above |
| 4. Full texts | 363 | 241 available (122 not, mostly IEEE and Springer) | — |
| 5. Frequently cited articles missing from the candidates (cited by at least five corpus articles; one expert addition) | references of the corpus | +12, 253 articles | `candidates.csv` (`origin`) |
| 6. Full-text check, deterministic pattern matching (criteria below) | 253 | 217 included, 31 unresolved, 5 excluded | `fulltext_check.csv` |

Screening (step 3) was done with an LLM (Claude) reading each title and a truncated abstract,
with three decisions: `keep`, `keep (to check)` (kept as well) and `reject`; no reason is recorded per article.

## Full-text criteria (step 6)

Applied by `scripts/validate.py` to the text extracted from the PDF (references removed, appendices kept),
with the closed lists of `criteria.json`.

| Criterion | Rule |
|---|---|
| C1 KGE task | link prediction, KG completion, triple classification, entity alignment... |
| C2 Benchmark | a dataset of the closed list, cited at least twice |
| C3 Metric | MRR, MR, Hits@k, accuracy, AUC, MAP..., cited at least twice |
| C4 Result table | a "Table N" caption with a metric and at least five numbers nearby |
| C5 Comparison | at least two baselines, or one and a comparison phrase |

`included`: C1–C5 all met. `excluded`: neither benchmark nor metric. `unresolved`: any other case.

## Files

- `candidates.csv`: the 253 articles of step 5, with the identifier used in the graph (`A001`...`A253`,
  IRI `https://w3id.org/ns4kge/id/article/a001`...), OpenAlex metadata and origin.
- `fulltext_check.csv`: verdict, criteria C1–C5 and the evidence found (tasks, datasets, metrics, baselines).
- `screening_survey_references.csv`, `screening_recent_citing.csv`: screening decisions of step 3.
- `criteria.json`: closed lists of the full-text check.
- `scripts/`: the scripts as run (`survey_refs.py`, `recent.py`, `find_gaps.py`, `validate.py`, `s2common.py`);
  paths are relative to the original working layout.

Article texts, PDFs and abstracts are not redistributed.
