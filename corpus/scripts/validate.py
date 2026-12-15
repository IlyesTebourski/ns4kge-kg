"""Validation déterministe des articles de corpus_final (recherche de texte, aucun LLM).

Pour chaque PDF : texte extrait (PyMuPDF), coupé avant « References », puis recherche des
listes fermées de corpus_final/validation_config.json.
  C1 tâche KGE          : au moins une tâche (link prediction, KG completion, triple classification…)
  C2 benchmarks         : au moins un dataset de la liste, cité >= 2 fois dans le corps
  C3 métriques          : au moins une métrique, citée >= 2 fois
  C4 tableau résultats  : au moins une légende « Table N » avec une métrique et >= 5 nombres à proximité
  C5 comparaison        : >= 2 baselines (modèles ou méthodes NS), ou 1 baseline + formule de comparaison
Verdict : VALIDE (C1..C5) / REJET (ni benchmark ni métrique) / A_REVOIR (le reste).
La colonne decision_manuelle (si remplie : VALIDE ou REJET) est conservée d'une exécution à l'autre
et donne verdict_final.
Sortie : corpus_final/validation.csv
Usage : python biblio/validate.py
"""
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pymupdf

FINAL = Path(__file__).resolve().parent.parent / "corpus_final"
CFG = json.loads((FINAL / "validation_config.json").read_text(encoding="utf-8"))
OUT = FINAL / "validation.csv"


def clean(t):
    t = unicodedata.normalize("NFKC", t)
    t = re.sub(r"[‐-―−]", "-", t)
    return re.sub(r"-\n(?=[a-z])", "", t)  # césures de fin de ligne


def body_text(path):
    doc = pymupdf.open(path)
    text = clean("\n".join(p.get_text() for p in doc))
    doc.close()
    # retire la liste de références : du titre « References » (après 30 % du texte)
    # jusqu'au début d'une annexe éventuelle, qui est conservée (tableaux souvent en annexe)
    cut = None
    for m in re.finditer(CFG["fin_du_corps"], text, flags=re.I | re.M):
        if m.start() > 0.3 * len(text):
            cut = m.start()
            break
    if cut is None:
        return text, False
    annexe = re.search(CFG["debut_annexe"], text[cut:], flags=re.I | re.M)
    tail = text[cut + annexe.start():] if annexe else ""
    return text[:cut] + "\n" + tail, True


def flex(pat):
    """Un espace dans un motif accepte aussi retour à la ligne / espaces multiples."""
    return pat.replace(" ", r"\s+")


def count(pattern, text, flags=re.I):
    return len(re.findall(pattern, text, flags))


def analyse(path):
    body, coupe = body_text(path)
    low = body.lower().replace("_", " ")  # « dbp15k_zh_en » -> « dbp15k zh en »
    r = {}

    taches = {k: count(flex(p), low) for k, p in CFG["taches"].items()}
    r["taches"] = ", ".join(k for k, n in taches.items() if n)
    c1 = any(taches.values())

    ds, familles = {}, set()
    for fam, d in CFG["datasets"].items():
        for name, pat in d.items():
            n = count(pat, low)
            if n >= 2:
                ds[name] = n
                familles.add(fam)
    r["datasets"] = ", ".join(f"{k} ({n})" for k, n in sorted(ds.items(), key=lambda x: -x[1]))
    r["familles_benchmarks"] = ", ".join(sorted(familles))
    insensible = "inductive" in low and count(r"\binductive\b", low) >= 3
    r["setting"] = "inductif" if ("inductif" in familles or insensible) else "transductif"
    if "inductif" in familles and familles - {"inductif"}:
        r["setting"] = "les_deux"
    c2 = bool(ds)

    met = {k: count(flex(p), low) for k, p in CFG["metriques"].items()}
    for k, p in CFG["metriques_sensible_casse"].items():
        met[k] = met.get(k, 0) + count(p, body, 0)
    met = {k: n for k, n in met.items() if n >= 2}
    r["metriques"] = ", ".join(sorted(met))
    c3 = bool(met)

    # tableaux de résultats : légende « Table N » + métrique + nombres dans une fenêtre autour
    w = CFG["regles"]["fenetre_tableau"]
    met_any = "|".join(flex(p) for p in CFG["metriques"].values())
    captions, n_res, seen_tables = [], 0, set()
    # légende « Table 3: … », « Table 3. … », « TABLE III » — en début de ligne ou non
    for m in re.finditer(r"\b(table|tab\.)\s*(\d+|[ivx]+)\s*[:.|]?[^\n]*", low):
        num_table = m.group(2)
        if num_table in seen_tables:  # un même tableau peut être cité plusieurs fois dans le texte
            continue
        zone = low[max(0, m.start() - w): m.end() + w]
        nums = len(re.findall(r"\b\d{1,3}[.,]\d{1,3}\b", zone))
        if re.search(met_any, zone) and nums >= 5:
            seen_tables.add(num_table)
            n_res += 1
            if len(m.group(0)) > 25:  # privilégier une vraie légende comme extrait
                captions.append(m.group(0).strip()[:160])
    r["nb_tableaux_resultats"] = n_res
    r["extrait"] = captions[0] if captions else ""
    c4 = n_res >= CFG["regles"]["min_tableaux_resultats"]

    bases = [b for b in CFG["baselines"] if re.search(r"(?<![\w-])" + re.escape(b) + r"(?![\w-])", body)]
    bases += [b for b in CFG["baselines_ns"] if re.search(r"\b" + re.escape(b) + r"\b", low)
              and b not in [x.lower() for x in bases]]
    r["baselines"] = ", ".join(bases[:15])
    comp = count(flex(CFG["comparaison"]), low)
    c5 = len(bases) >= CFG["regles"]["min_baselines"] or (len(bases) >= 1 and comp > 0)

    crit = {"C1_tache": c1, "C2_benchmarks": c2, "C3_metriques": c3, "C4_tableaux": c4, "C5_comparaison": c5}
    r.update({k: "oui" if v else "non" for k, v in crit.items()})
    manque = [k for k, v in crit.items() if not v]
    if not manque:
        r["verdict"], r["raison"] = "VALIDE", ""
    elif not c2 and not c3:
        r["verdict"], r["raison"] = "REJET", "ni benchmark KGE ni métrique"
    else:
        r["verdict"], r["raison"] = "A_REVOIR", "manque : " + ", ".join(manque)
    r["references_coupees"] = "oui" if coupe else "non"
    return r


def main():
    with (FINAL / "articles.csv").open(encoding="utf-8-sig", newline="") as f:
        articles = list(csv.DictReader(f))
    manuel = {}
    if OUT.exists():
        with OUT.open(encoding="utf-8-sig", newline="") as f:
            manuel = {r["id"]: r.get("decision_manuelle", "") for r in csv.DictReader(f)}

    cols = ["id", "titre", "type", "verdict_final", "verdict", "decision_manuelle", "raison",
            "C1_tache", "C2_benchmarks", "C3_metriques", "C4_tableaux", "C5_comparaison",
            "setting", "familles_benchmarks", "datasets", "metriques", "nb_tableaux_resultats",
            "baselines", "taches", "extrait", "references_coupees"]
    out = []
    for a in articles:
        try:
            r = analyse(FINAL / a["pdf"])
        except Exception as e:
            r = {"verdict": "A_REVOIR", "raison": f"PDF illisible : {e}"}
        r.update(id=a["id"], titre=a["titre"], type=a["type"], decision_manuelle=manuel.get(a["id"], ""))
        r["verdict_final"] = r["decision_manuelle"] or r["verdict"]
        out.append(r)

    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} articles -> {OUT.name}")
    print("verdicts :", dict(Counter(r["verdict_final"] for r in out)))
    print("par type :", dict(Counter((r["type"], r["verdict_final"]) for r in out)))
    print("critères manquants (A_REVOIR) :",
          dict(Counter(k for r in out if r["verdict"] == "A_REVOIR"
                       for k in ("C1_tache", "C2_benchmarks", "C3_metriques", "C4_tableaux", "C5_comparaison")
                       if r.get(k) == "non")))
    print("setting :", dict(Counter(r.get("setting", "") for r in out)))


if __name__ == "__main__":
    main()
