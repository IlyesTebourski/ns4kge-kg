# NS4KGE Knowledge Graph

Experimental configurations reported in scientific articles on negative sampling (NS) for
knowledge graph embeddings (KGE), extracted by the NS4KGE extraction pipeline and described with
the NS4KGE ontology V3, with PROV-O provenance.

Version **3.0.0** (ESWC 2027). DOI: *to be assigned by Zenodo on release*. License: CC BY 4.0.
The V2 release used by the ISWC 2026 poster is tag `v1.0.2-paper` (DOI [10.5281/zenodo.20160636](https://doi.org/10.5281/zenodo.20160636)).

## Contents
- `kg/ns4kge_kg_v3.ttl` — the graph: 178,603 triples, 12,109 configurations from 209 of the 217
  corpus articles, 926 KGE models, 377 NS methods, 136 datasets. Conforms to the SHACL shapes of the
  ontology (`validation/v3/shacl_report.txt`).
- `validation/v3/` — deterministic text check of the extracted entities (summary, every checked
  item, candidates missed by the three runs) and LLM judge of the configurations (report and protocol).
- `reports/v3/` — statistics of the graph and builder report (counts, rejected rows).
- `corpus/` — selection of the 217 articles: screening decisions, candidates, full-text criteria
  C1–C5 with per-article verdicts, and the scripts.
- `gnn/` — GNN study (paper, Section 5): ten arXiv graph classification articles (`articles.csv`)
  processed by Claude Opus 5.5 with prompts adapted to GNNs; raw outputs (`runs/`), text check and
  judge results (`validation/`), and the 238 confirmed configurations as RDF with the GNN module
  (`ns4kge_gnn_study.ttl`, conforms to the core and GNN shapes). Not part of the main graph.
- `links/external_links.ttl` — VoID alignment of the main benchmarks with the knowledge graphs they
  are sampled from.
- `kg/ns4kge_populated.ttl`, `per_article/`, `provenance/`, `dcat.ttl`, `croissant.json` — V2 graph
  and its metadata, kept unchanged.

## How the graph is built
Each article is processed by three LLMs (Claude Opus 5.5, DeepSeek V4 Pro, Gemma 4 31B; prompts
v3.1). The graph is the union of the three runs, filtered by two validations:
- an entity of the text is kept when the deterministic text check finds it in the article with the
  right type;
- a configuration is kept when the LLM judge (GPT-6.2 Sol, one canary per article) confirms its score
  in the tables; rejected configurations are removed, not corrected.

The role of a component (proposed or mentioned) and the numeric training settings come from Claude
Opus 5.5. Every configuration and training setting is linked with `prov:wasGeneratedBy` to the
extraction runs that produced it (LLM agent, prompt version, pipeline commit, parsed input).

## Identifiers
- Dataset: `https://w3id.org/ns4kge/kg` (described in the graph as `void:Dataset` and `dcat:Dataset`).
- Instances: `https://w3id.org/ns4kge/id/<kind>/<slug>`, e.g. `id/article/a013`,
  `id/kge-model/complex`, `id/dataset/fb15k-237`.
- Configurations: `id/configuration/<article>/<hash>`, the hash being derived from the content, so
  the same configuration extracted by several runs gets one IRI.
- Ontology: `https://w3id.org/ns4kge/core`, `https://w3id.org/ns4kge/kge`
  ([ns4kge-ontology](https://github.com/IlyesTebourski/ns4kge-ontology)).

## Query
The competency questions are SPARQL files in the pipeline repository (`queries/`). For example,
the most evaluated (NS method, KGE model) combinations:

```sparql
PREFIX ns4kge: <https://w3id.org/ns4kge/core#>
PREFIX kge: <https://w3id.org/ns4kge/kge#>
SELECT ?ns ?model (COUNT(DISTINCT ?article) AS ?articles) WHERE {
  ?article ns4kge:hasConfiguration ?c .
  ?c kge:hasNSMethod ?ns ; kge:hasKGEModel ?model .
} GROUP BY ?ns ?model ORDER BY DESC(?articles) LIMIT 10
```

## Rebuild and validate
From the [pipeline](https://github.com/IlyesTebourski/ns4kge-extraction-pipeline) folder:

```bash
uv run nofacts-check-text RUN1 RUN2 RUN3 --md-dir PATH/TO/md --all-articles --out runs/_kg/text_check_all
uv run nofacts-fuse RUN1 RUN2 RUN3 --text-check runs/_kg/text_check_all --judge runs/_validation/judge
uv run nofacts-validate --data runs/_kg/ns4kge_kg_v3.ttl
```

Rebuilding requires the parsed articles, which are not redistributed (see below).

## Source text boundary
The source articles are not redistributed, as they may be copyrighted by their publishers or
authors. The graph contains structured metadata and extracted values, not prose from the articles;
`corpus/` lists the articles with their DOI or URL.

## Limitations
- The graph is an LLM extraction validated by code and by an LLM judge, not ground truth.
- It covers the 217 articles of the corpus, not the whole KGE literature.
- Training settings are attached to the article, not to each configuration; settings that articles
  omit are absent.
- Naming variations can leave duplicate entries, especially for components that appear in one
  article only.

## Maintenance
Maintained by Ilyes Tebourski (LISN, Université Paris-Saclay) during the PhD (until at least 2028).
New releases get a new version, tag and Zenodo DOI; instance IRIs under `https://w3id.org/ns4kge/id/`
stay stable.

## License
KG data, validation and provenance files are licensed under CC BY 4.0.
