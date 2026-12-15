"""Outils partagés : client Semantic Scholar (1 req/s, retry, cache), clés, normalisation."""
import json
import os
import re
import time
import unicodedata
from pathlib import Path

import requests

BASE = "https://api.semanticscholar.org/graph/v1"
FIELDS = "paperId,title,year,venue,externalIds"
HERE = Path(__file__).resolve().parent
CACHE_PATH = HERE / ".cache_s2.json"

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
ARXIV_RE = re.compile(
    r"arXiv\s*:\s*(\d{4}\.\d{4,5}(?:v\d+)?|[a-z\-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)",
    re.IGNORECASE,
)


# ---------- normalisation ----------
def norm_title(t):
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9 ]+", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()


def norm_doi(d):
    if not d:
        return ""
    d = d.strip().rstrip(".,;:)]}").lower()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)
    return d


def norm_arxiv(a):
    if not a:
        return ""
    a = a.strip()
    a = re.sub(r"^arxiv\s*:\s*", "", a, flags=re.IGNORECASE)
    return re.sub(r"v\d+$", "", a)


def make_key(s2_id="", doi="", arxiv="", titre=""):
    if s2_id:
        return s2_id
    if doi:
        return norm_doi(doi)
    if arxiv:
        return norm_arxiv(arxiv)
    return norm_title(titre)


def ids_of(row):
    """Ensemble d'identifiants typés d'une ligne (pour le dédoublonnage)."""
    out = set()
    if row.get("s2_id"):
        out.add("s2:" + row["s2_id"])
    if row.get("doi"):
        out.add("doi:" + norm_doi(row["doi"]))
    if row.get("arxiv"):
        out.add("arxiv:" + norm_arxiv(row["arxiv"]))
    if row.get("titre"):
        nt = norm_title(row["titre"])
        if len(nt) > 15:
            out.add("titre:" + nt)
    return out


def from_s2(p):
    """Convertit un objet paper S2 en dict aux colonnes du projet."""
    if not p:
        return None
    ext = p.get("externalIds") or {}
    return {
        "s2_id": p.get("paperId") or "",
        "titre": (p.get("title") or "").strip(),
        "annee": str(p.get("year") or ""),
        "venue": p.get("venue") or "",
        "doi": norm_doi(ext.get("DOI") or ""),
        "arxiv": norm_arxiv(ext.get("ArXiv") or ""),
    }


# ---------- client ----------
class S2Unavailable(Exception):
    """L'API n'a pas répondu (429 répétés, erreur serveur) : ce n'est PAS un « non trouvé »."""


class S2Client:
    def __init__(self, min_interval=1.05, max_retries=4):
        self.min_interval = min_interval
        self.max_retries = max_retries
        self._last = 0.0
        self.session = requests.Session()
        key = os.environ.get("S2_API_KEY")
        if key:
            self.session.headers["x-api-key"] = key
        self.cache = {}
        if CACHE_PATH.exists():
            try:
                self.cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
            except Exception:
                self.cache = {}
        self.n_requests = 0

    def save_cache(self):
        CACHE_PATH.write_text(json.dumps(self.cache), encoding="utf-8")

    def _wait(self):
        dt = time.monotonic() - self._last
        if dt < self.min_interval:
            time.sleep(self.min_interval - dt)
        self._last = time.monotonic()

    def get(self, path, params=None):
        """GET avec cache ; renvoie le JSON, ou None si 404 / échec définitif."""
        ckey = path + "?" + json.dumps(params or {}, sort_keys=True)
        if ckey in self.cache:
            return self.cache[ckey]
        backoff = 2.0
        for _ in range(self.max_retries):
            self._wait()
            self.n_requests += 1
            try:
                r = self.session.get(BASE + path, params=params, timeout=30)
            except requests.RequestException:
                time.sleep(backoff)
                backoff *= 2
                continue
            if r.status_code == 200:
                data = r.json()
                self.cache[ckey] = data
                self.save_cache()
                return data
            if r.status_code in (400, 404):
                self.cache[ckey] = None
                return None
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)
                continue
            raise S2Unavailable(f"HTTP {r.status_code}")
        raise S2Unavailable("trop de 429 / erreurs serveur")

    def paper(self, ident):
        return self.get(f"/paper/{ident}", {"fields": FIELDS})

    def match_title(self, title):
        data = self.get("/paper/search/match", {"query": title, "fields": FIELDS})
        if data and data.get("data"):
            return data["data"][0]
        return None
