"""Récupère les références de surveys via OpenAlex -> survey_refs.csv (brut, à classer).

Usage : python biblio/survey_refs.py arXiv:2002.00819 DOI:10.1109/TKDE.2017.2754499 ...
Fusionne avec un survey_refs.csv existant (une ligne par référence, colonne `surveys`).
"""
import csv
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
OUT = HERE / "survey_refs.csv"
API = "https://api.openalex.org"
COLS = ["openalex_id", "titre", "annee", "venue", "doi", "auteurs", "nb_citations",
        "pdf_libre", "surveys", "resume"]
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "biblio-script/1.0"


def get(path, params=None):
    for attempt in range(8):
        time.sleep(0.2)
        try:
            r = SESSION.get(API + path, params=params, timeout=30)
        except requests.RequestException:
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        wait = 2 ** attempt
        if r.status_code == 429:  # OpenAlex indique combien attendre
            try:
                wait = float(r.json().get("retryAfter") or r.headers.get("Retry-After") or 30)
            except Exception:
                wait = 30
            print(f"  (OpenAlex limite les requêtes : pause {wait:.0f} s)", flush=True)
        time.sleep(min(wait + 1, 90))
    raise RuntimeError(f"OpenAlex ne répond pas : {path}")


def resolve(ident):
    """Trouve le work OpenAlex du survey ; si plusieurs versions (arXiv / revue),
    garde celle qui a le plus de références."""
    kind, _, val = ident.partition(":")
    kind = kind.lower()
    candidates = []
    if kind == "titre":  # recherche par titre : versions au titre identique
        s = get("/works", {"search": val, "per-page": 10})
        target = val.lower().strip()
        w = None
        for x in (s or {}).get("results", []):
            if (x.get("title") or "").lower().strip() == target:
                candidates.append(x)
        return max(candidates, key=lambda x: len(x.get("referenced_works") or [])) if candidates else None
    doi = val if kind == "doi" else f"10.48550/arXiv.{val}"
    w = get(f"/works/doi:{doi}")
    if w:
        candidates.append(w)
        # autres versions du même article (ex. version revue d'un preprint arXiv)
        title = (w.get("title") or "").replace(",", " ")
        s = get("/works", {"filter": f"title.search:{title}", "per-page": 10})
        for x in (s or {}).get("results", []):
            if (x.get("title") or "").lower().strip() == (w.get("title") or "").lower().strip():
                candidates.append(x)
    if not candidates:
        return None
    return max(candidates, key=lambda x: len(x.get("referenced_works") or []))


def abstract(inv):
    if not inv:
        return ""
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def fetch_works(ids):
    out = []
    short = [i.rsplit("/", 1)[-1] for i in ids]
    for k in range(0, len(short), 50):
        chunk = short[k:k + 50]
        data = get("/works", {"filter": "openalex_id:" + "|".join(chunk), "per-page": 50,
                              "select": "id,title,publication_year,primary_location,doi,abstract_inverted_index,"
                                        "authorships,cited_by_count,open_access"})
        out.extend((data or {}).get("results", []))
    return out


def load():
    if not OUT.exists():
        return {}
    with OUT.open(encoding="utf-8-sig", newline="") as f:
        return {r["openalex_id"]: r for r in csv.DictReader(f)}


def main(idents):
    rows = load()
    for ident in idents:
        w = resolve(ident)
        if not w:
            print(f"{ident}: introuvable dans OpenAlex")
            continue
        refs = w.get("referenced_works") or []
        print(f"{ident}: « {w.get('title')} » ({w.get('publication_year')}) -> {len(refs)} références")
        for x in fetch_works(refs):
            oid = x["id"].rsplit("/", 1)[-1]
            src = ((x.get("primary_location") or {}).get("source") or {})
            names = [(a.get("author") or {}).get("display_name") or "" for a in x.get("authorships") or []]
            auteurs = ", ".join(names[:3]) + (" et al." if len(names) > 3 else "")
            fresh = {
                "openalex_id": oid, "titre": x.get("title") or "", "annee": str(x.get("publication_year") or ""),
                "venue": src.get("display_name") or "",
                "doi": (x.get("doi") or "").replace("https://doi.org/", ""),
                "auteurs": auteurs, "nb_citations": str(x.get("cited_by_count") or 0),
                "pdf_libre": (x.get("open_access") or {}).get("oa_url") or "",
                "surveys": "", "resume": abstract(x.get("abstract_inverted_index"))[:1500]}
            r = rows.setdefault(oid, fresh)
            for k, v in fresh.items():  # complète les colonnes ajoutées après coup
                if k != "surveys" and not r.get(k):
                    r[k] = v
            s = set(filter(None, r["surveys"].split(";")))
            s.add(ident)
            r["surveys"] = ";".join(sorted(s))
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows.values())
    n_abs = sum(1 for r in rows.values() if r["resume"])
    print(f"{len(rows)} références uniques dans {OUT.name} ({n_abs} avec résumé)")


if __name__ == "__main__":
    main(sys.argv[1:])
