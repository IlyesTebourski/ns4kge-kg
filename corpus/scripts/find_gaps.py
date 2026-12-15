"""Cherche les « gros oublis » : articles très cités PAR le corpus mais absents du corpus.

1. récupère les références (referenced_works) de chaque article de corpus_final/articles.csv ;
2. compte, pour chaque référence, combien d'articles du corpus la citent (nb_cite_par_corpus) ;
3. garde celles citées par >= SEUIL articles et absentes du corpus, avec leurs métadonnées.
Sortie : biblio/oublis_potentiels.csv (trié par nb_cite_par_corpus décroissant).
Usage : python biblio/find_gaps.py [seuil]   (défaut 5)
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from s2common import norm_title
from survey_refs import abstract, get

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent / "corpus_final" / "articles.csv"
SEUIL = int(sys.argv[1]) if len(sys.argv) > 1 else 5

with FINAL.open(encoding="utf-8-sig", newline="") as f:
    corpus = list(csv.DictReader(f))
ids = [r["openalex_id"] for r in corpus if r["openalex_id"]]
in_corpus_ids = set(ids)
in_corpus_titles = {norm_title(r["titre"]) for r in corpus}


def batch_get(oids, select):
    out = []
    for k in range(0, len(oids), 50):
        chunk = oids[k:k + 50]
        data = get("/works", {"filter": "openalex_id:" + "|".join(chunk), "per-page": 50, "select": select})
        out.extend((data or {}).get("results", []))
    return out


# 1-2. références du corpus
count, cited_by = Counter(), defaultdict(list)
id2corpus = {r["openalex_id"]: r["id"] for r in corpus}
for w in batch_get(ids, "id,referenced_works"):
    src = id2corpus.get(w["id"].rsplit("/", 1)[-1], "?")
    for ref in set(w.get("referenced_works") or []):
        rid = ref.rsplit("/", 1)[-1]
        count[rid] += 1
        cited_by[rid].append(src)
print(f"{len(ids)} articles du corpus, {len(count)} références distinctes")

# 3. candidats absents du corpus
cand = [rid for rid, n in count.items() if n >= SEUIL and rid not in in_corpus_ids]
rows = []
for w in batch_get(cand, "id,title,publication_year,primary_location,doi,cited_by_count,"
                         "authorships,abstract_inverted_index,open_access"):
    rid = w["id"].rsplit("/", 1)[-1]
    if norm_title(w.get("title") or "") in in_corpus_titles:  # même article, autre id OpenAlex
        continue
    src = ((w.get("primary_location") or {}).get("source") or {})
    names = [(a.get("author") or {}).get("display_name") or "" for a in w.get("authorships") or []]
    rows.append({"openalex_id": rid, "nb_cite_par_corpus": count[rid],
                 "titre": w.get("title") or "", "annee": w.get("publication_year") or "",
                 "venue": src.get("display_name") or "",
                 "auteurs": ", ".join(names[:3]) + (" et al." if len(names) > 3 else ""),
                 "nb_citations": w.get("cited_by_count") or 0,
                 "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                 "pdf_libre": (w.get("open_access") or {}).get("oa_url") or "",
                 "cite_par": " ".join(sorted(cited_by[rid])[:15]),
                 "resume": abstract(w.get("abstract_inverted_index"))[:600]})
rows.sort(key=lambda r: -r["nb_cite_par_corpus"])
with (HERE / "oublis_potentiels.csv").open("w", encoding="utf-8-sig", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wr.writeheader()
    wr.writerows(rows)
print(f"{len(rows)} références citées par >= {SEUIL} articles du corpus et absentes -> oublis_potentiels.csv")
# contrôle : Bringing Light (A242) aurait-il été détecté ?
print("contrôle Bringing Light (W3037161253) cité par", count.get("W3037161253", 0), "articles du corpus")
