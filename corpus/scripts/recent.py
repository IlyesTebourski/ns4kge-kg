"""Cherche les articles récents (2024-2026) via OpenAlex : mots-clés + citations d'articles clés.

Usage :
  python biblio/recent.py collecte ns    -> recent_raw.csv (fusion, sans ce que tu as déjà)
  python biblio/recent.py build          -> nouveaux_2024_2026.csv (à partir de classement_recent.csv)
"""
import csv
import sys
from pathlib import Path

from s2common import norm_title
from survey_refs import abstract, get

HERE = Path(__file__).resolve().parent
YEARS = "publication_year:2024-2026"
SELECT = ("id,title,publication_year,publication_date,primary_location,doi,type,"
          "abstract_inverted_index,authorships,cited_by_count,open_access")

QUERIES = {
    "ns": [
        ("cite KBGAN", YEARS + ",cites:W2963485453"),
        ("cite NSCaching", YEARS + ",cites:W2905267911"),
        ("cite SANS", YEARS + ",cites:W3088352442"),
        ("cite revue NS", YEARS + ",cites:W4404089523"),
    ],
    "ns_mots": [  # recherche plein texte : bridée sans clé API
        ("mots-cles NS", YEARS + ',title_and_abstract.search:"negative sampling" "knowledge graph"'),
    ],
    "kge": [
        ("mots-cles KGE", YEARS + ',title_and_abstract.search:"knowledge graph embedding" "link prediction"'),
    ],
}
RAW_COLS = ["openalex_id", "titre", "auteurs", "annee", "date", "venue", "preprint", "doi",
            "nb_citations", "pdf_libre", "trouve_par", "resume"]


def read(name):
    p = HERE / name
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows, cols):
    with (HERE / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def fetch_all(flt):
    out, cursor = [], "*"
    while cursor:
        data = get("/works", {"filter": flt, "per-page": 200, "cursor": cursor, "select": SELECT})
        if not data:
            break
        out.extend(data.get("results", []))
        cursor = (data.get("meta") or {}).get("next_cursor")
        if not data.get("results"):
            break
    return out


def to_row(x):
    src = ((x.get("primary_location") or {}).get("source") or {})
    names = [(a.get("author") or {}).get("display_name") or "" for a in x.get("authorships") or []]
    venue = src.get("display_name") or ""
    preprint = x.get("type") == "preprint" or "arxiv" in venue.lower() or src.get("type") == "repository"
    return {"openalex_id": x["id"].rsplit("/", 1)[-1], "titre": (x.get("title") or "").strip(),
            "auteurs": ", ".join(names[:3]) + (" et al." if len(names) > 3 else ""),
            "annee": str(x.get("publication_year") or ""), "date": x.get("publication_date") or "",
            "venue": venue, "preprint": "oui" if preprint else "",
            "doi": (x.get("doi") or "").replace("https://doi.org/", ""),
            "nb_citations": str(x.get("cited_by_count") or 0),
            "pdf_libre": (x.get("open_access") or {}).get("oa_url") or "",
            "trouve_par": "", "resume": abstract(x.get("abstract_inverted_index"))[:1500]}


def collecte(theme):
    known = {norm_title(r["titre"]) for f in ("titres.csv", "base.csv", "candidats.csv") for r in read(f)}
    rows = {r["openalex_id"]: r for r in read("recent_raw.csv")}
    by_title = {norm_title(r["titre"]): r for r in rows.values()}
    for label, flt in QUERIES[theme]:
        try:
            works = fetch_all(flt)
        except RuntimeError as e:
            print(f"{label:<16} ÉCHEC ({e}) — à relancer plus tard, le reste est conservé")
            continue
        print(f"{label:<16} {len(works)} articles", flush=True)
        for x in works:
            r = to_row(x)
            key = norm_title(r["titre"])
            if not key or key in known:
                continue
            cur = rows.get(r["openalex_id"]) or by_title.get(key)
            if not cur:
                cur = rows[r["openalex_id"]] = by_title[key] = r
            tags = set(filter(None, cur["trouve_par"].split(";")))
            tags.add(label)
            cur["trouve_par"] = ";".join(sorted(tags))
    write("recent_raw.csv", rows.values(), RAW_COLS)
    print(f"{len(rows)} articles uniques (hors ta base et tes candidats) -> recent_raw.csv")


def build():
    raw = {r["openalex_id"]: r for r in read("recent_raw.csv")}
    out = []
    for c in read("classement_recent.csv"):
        if c["decision"] in ("garde", "a_verifier") and c["openalex_id"] in raw:
            r = dict(raw[c["openalex_id"]])
            r["type"] = c["type"]
            r["a_verifier"] = "oui" if c["decision"] == "a_verifier" else ""
            out.append(r)
    order = {"methode_NS": 0, "methode_KGE": 1, "evaluation": 2}
    out.sort(key=lambda r: (r["a_verifier"], order.get(r["type"], 9), r["date"]), reverse=False)
    cols = ["titre", "auteurs", "annee", "date", "venue", "preprint", "type", "a_verifier",
            "nb_citations", "trouve_par", "doi", "pdf_libre", "resume"]
    write("nouveaux_2024_2026.csv", out, cols)
    from collections import Counter
    cnt = Counter((r["type"], r["a_verifier"]) for r in out)
    print(f"{len(out)} articles -> nouveaux_2024_2026.csv")
    for (t, v), n in sorted(cnt.items()):
        print(f"  {t:<12} {'a_verifier' if v else 'sur':<10} {n}")


if __name__ == "__main__":
    if sys.argv[1] == "collecte":
        collecte(sys.argv[2])
    else:
        build()
