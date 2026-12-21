#!/usr/bin/env python3
"""Diandza (`www.diandza.ga`, Gabon): the offers of the public employment service (PNPE, formerly
ONE), read from the Firestore query the site's own page sends.

  diandza.py jobs [--limit N]

THE ROUTE (owner, 2026-12-21, Q80: «oui»)

`/` is a Nuxt single-page app with no API of its own. Its offer list («Offres d'emploi N») is read
in the browser from Firebase / Firestore with the web key and project the page's own bundle
carries. Q80 lets this adapter read it the same way, under four bounds:

- **The key is read from the page's configuration on every run, never written here.** `/` names
  its scripts (`/_nuxt/*.js`); the one carrying `apiKey:"…",authDomain:"…",projectId:"…"` gives
  both. Missing → exit 6, nothing sent to Firestore. The key is never printed.
- **No sign-in of any kind** (the app's code calls no anonymous sign-in; measured 2026-12-21),
  no cookie, no account.
- **Only the query the page itself sends for its list:** the collection group `offreEntreprise`
  where `isPublished == true` — the page sends it to count its «Offres d'emploi N» and pages the
  same query 4 at a time by `createdAt`. No other collection, no wider query.
- **No personal data.** The query asks Firestore for an explicit **projection** (`select`) of the
  offer's own fields, listed in `FIELDS`, and receives nothing else: no free text, no company id,
  no other field of the document.

`robots.txt` on `www.diandza.ga` answers the app's HTML shell (no rules can be read);
`firestore.googleapis.com/robots.txt` answers 404 (no rules). Terms: `/site/conditionsgenerales`,
read 2026-12-20, `no-clause`; every offer is anonymous (4.2). No `Crawl-delay`: 2 s are ours.

WHAT IS OPEN

The page lists every published offer, closed or not. **An offer whose own `dateCloture` has
passed is never emitted**; one without a readable date is counted and not emitted. The run
states the count emitted against the number of published offers the page shows.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.diandza.ga"
PAGE = f"https://{HOST}/"
FIRESTORE = "firestore.googleapis.com"
GROUP = "offreEntreprise"
# The offer's own fields, and only these, are asked for (an explicit projection): nothing else is received.
FIELDS = ("intitule", "typeContrat", "places", "ville", "dateCloture", "createdAt",
          "experience", "competences", "diplomes", "langues", "isPublished")
SCRIPT_RE = re.compile(r'<script[^>]*\bsrc="(/_nuxt/[A-Za-z0-9]+\.js)"')
CONFIG_RE = re.compile(r'apiKey:"(AIza[0-9A-Za-z_-]{30,45})",authDomain:"[a-z0-9.-]+",projectId:"([a-z0-9-]{4,40})"')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #2536: what a `jobs` run must produce to count as working — title, url, ledger_id on every
# offer emitted. **SCOPE: the published offers whose own closing date is today or later.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[diandza] {msg}", file=sys.stderr)


_PACE = {HOST: Pace(HOST, own=2.0), FIRESTORE: Pace(FIRESTORE, own=2.0)}


def run_query_url(project):
    return f"https://{FIRESTORE}/v1/projects/{project}/databases/(default)/documents:runQuery"


def query_body():
    return {"structuredQuery": {
        "select": {"fields": [{"fieldPath": f} for f in FIELDS]},
        "from": [{"collectionId": GROUP, "allDescendants": True}],
        "where": {"fieldFilter": {"field": {"fieldPath": "isPublished"}, "op": "EQUAL",
                                  "value": {"booleanValue": True}}}}}


def _ours(url, data):
    """The page, its scripts, and the one Firestore query — nothing else."""
    s = urllib.parse.urlsplit(url)
    if s.scheme != "https":
        return False
    if s.netloc == HOST:
        return data is None and not s.query and (url == PAGE or bool(re.fullmatch(r"/_nuxt/[A-Za-z0-9]+\.js", s.path)))
    if s.netloc == FIRESTORE:
        return (bool(re.fullmatch(r"/v1/projects/[a-z0-9-]{4,40}/databases/\(default\)/documents:runQuery", s.path))
                and data is not None and json.loads(data) == query_body())
    return False


def _robots_gate(url):
    """The rules first, then the pace: one seam, so a bench can stub both."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{parts.netloc}{parts.path}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{parts.netloc}{parts.path}: {a['reason']}", EXIT_REFUSED)
    _PACE[parts.netloc].wait()


def request(url, data=None, key=None):
    """Every request of a run goes through here: the address and body first, then the rules and the pace."""
    if not _ours(url, data):
        die(f"{urllib.parse.urlsplit(url).netloc}{urllib.parse.urlsplit(url).path}: not the page, one of its "
            f"scripts or its own list query — never sent")
    return fetch(url, data, key)


def fetch(url, data=None, key=None):
    _robots_gate(url)
    full = url + ("?" + urllib.parse.urlencode({"key": key}) if key else "")
    headers = {"User-Agent": UA, "Accept": "application/json, text/html;q=0.9"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(wire_url(full), data=data, headers=headers)
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def configuration(get, page):
    """(key, project, scripts read) from the scripts `/` names, in its order."""
    n = 0
    for path in dict.fromkeys(SCRIPT_RE.findall(page)):
        code, js = get(f"https://{HOST}{path}")
        n += 1
        m = CONFIG_RE.search(js) if code == 200 else None
        if m:
            return m.group(1), m.group(2), n
    return None, None, n


def value(v):
    """A Firestore typed value as plain Python."""
    if not isinstance(v, dict) or not v:
        return None
    k, x = next(iter(v.items()))
    if k == "mapValue":
        return {a: value(b) for a, b in (x.get("fields") or {}).items()}
    if k == "arrayValue":
        return [value(i) for i in (x.get("values") or [])]
    if k == "integerValue":
        return int(x)
    return x


def closing(s):
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", str(s or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def words(xs):
    out = []
    for x in xs or []:
        x = x.get("libelle") if isinstance(x, dict) else x
        if isinstance(x, str) and x.strip():
            out.append(re.sub(r"\s+", " ", x).strip())
    return out


def record(doc):
    name = doc.get("name") or ""
    oid = name.rsplit("/", 1)[-1] if "/offreEntreprise/" in name else None
    f = {k: value(v) for k, v in (doc.get("fields") or {}).items() if k in FIELDS}
    title = re.sub(r"\s+", " ", str(f.get("intitule") or "")).strip()
    if not oid or not title:
        return None
    try:
        posts = int(str(f.get("places") or "").strip())
    except ValueError:
        posts = None
    exp = f.get("experience") if isinstance(f.get("experience"), dict) else {}
    comp = f.get("competences") if isinstance(f.get("competences"), dict) else {}
    return {
        "source": "diandza", "country": "GA",
        "ledger_id": f"diandza:{oid}", "id": oid, "url": PAGE,
        "title": title,
        "contract": f.get("typeContrat") or None,
        "towns": words(f.get("ville")),
        "posts": posts,
        "posted": (str(f.get("createdAt") or "")[:10] or None),
        "closes": closing(f.get("dateCloture")),
        "experience": " ".join(str(exp.get(k) or "") for k in ("value", "type")).strip() or None,
        "skills": words(comp.get("tech")) + words(comp.get("metier")),
        "diplomas": words(f.get("diplomes")),
        "languages": words(f.get("langues")),
        "published": f.get("isPublished") is True,
    }


def cmd_jobs(a, get=request, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    code, page = get(PAGE)
    if code != 200:
        die(f"{PAGE}: " + (f"HTTP {code}" if code else f"no answer ({page})"))
    key, project, read = configuration(get, page)
    if not key:
        die(f"{PAGE}: none of the {read} script(s) the page names carries the Firebase configuration — the page "
            f"changed; the key is read from the page on every run (Q80), so Firestore is not asked.", EXIT_PARTIAL)
    note(f"Firebase configuration read from the page's own script ({read} read); the key is not printed.")
    code, body = get(run_query_url(project), json.dumps(query_body()).encode(), key)
    try:
        rows = json.loads(body) if code == 200 else None
    except ValueError:
        rows = None
    if not isinstance(rows, list):
        die(f"{FIRESTORE} runQuery: " + (f"HTTP {code}" if code != 200 else "not the answer's shape"),
            EXIT_PARTIAL if code == 200 else EXIT_BROKEN)
    docs = [r["document"] for r in rows if isinstance(r, dict) and isinstance(r.get("document"), dict)]
    outside = {k for d in docs for k in (d.get("fields") or {}) if k not in FIELDS}
    if outside:
        die(f"{FIRESTORE} runQuery: the answer carries {len(outside)} field(s) outside the projection asked for — "
            f"nothing emitted; the names are not printed either.", EXIT_PARTIAL)
    seen, emitted = set(), 0
    rep = {"expired": 0, "undated": 0, "unpublished": 0, "unreadable": 0}
    for doc in docs:
        rec = record(doc)
        if rec is None:
            rep["unreadable"] += 1
            continue
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if not rec.pop("published"):
            rep["unpublished"] += 1
            continue
        if rec["closes"] is None:
            rep["undated"] += 1
            continue
        if rec["closes"] < today:
            rep["expired"] += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(f"{emitted} offer(s) emitted, closing today ({today}) or later, against {len(seen)} published offer(s) "
         f"the page shows as «Offres d'emploi»: {rep['expired']} past their closing date, {rep['undated']} without "
         f"a readable one, {rep['unpublished']} not published (none of these emitted), {rep['unreadable']} unreadable.")
    if rep["unreadable"]:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Diandza (Gabon)'s open offers, through the Firestore query its page sends.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the published offers whose closing date is today or later")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
