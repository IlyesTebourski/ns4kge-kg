# Changelog

## v3 (branch `v3`, 2026-12-14, not yet released)

Knowledge graph built with the NS4KGE V3 ontology (core + kge modules) and the extraction
pipeline v3 (`nofacts-fuse`), from three LLM runs over the 217 corpus articles
(Claude Opus 5.5, DeepSeek V4 Pro, Gemma 4 31B; prompts v3.1).

- `kg/ns4kge_kg_v3.ttl`: 178,603 triples, 12,109 configurations from 209 articles,
  926 KGE models (262 variants, `isVariantOf`), 377 NS methods (43 variants), 136 datasets,
  6 tasks, 24 metrics. Conforms to the SHACL shapes (`validation/v3/shacl_report.txt`).
- Fusion rules: union of the three runs; a configuration is kept when the LLM judge confirms
  it (contradicted and unverifiable configurations removed, no top-3 selection); an entity of
  the text is kept when the deterministic text check finds it in the article with the right
  type; the role (proposed / mentioned) and numeric training settings come from Claude Opus 5.5.
- `validation/v3/`: deterministic text check (summary, every checked item, candidates missed
  by the three runs), LLM judge report and protocol (GPT-6.2 Sol, one canary per article,
  212/214 canaries rejected).
- `reports/v3/`: statistics of the graph and builder report (counts, rejected rows).

The V2 graph (`kg/ns4kge_populated.ttl`) and its reports are unchanged.
