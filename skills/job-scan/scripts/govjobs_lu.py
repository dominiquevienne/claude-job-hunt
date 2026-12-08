#!/usr/bin/env python3
"""GovJobs (`govjobs.public.lu`) — the Luxembourg State's recruitment portal, read through its own search, which its rules re-open.

  govjobs_lu.py list [--limit N]
  govjobs_lu.py ad --url https://govjobs.public.lu/fr/…-<n>.html

THE SITE SEARCH WITH NO QUERY IS THE WHOLE LIST, AND IT COUNTS ITSELF

`/fr/rechercher-parmi-offres-emploi.html` — the target of the root's search
form, asked with no `q` — lists every open post, 20 to a page, and states
«259 résultat(s) trouvé(s)» on every page; the root states «Nous avons 259
offres d'emploi» the same minute (2026-12-07 11:15 UTC; 242 at 05:59). It
holds the State's posts (`/fr/postuler/postes-ouverts/…`: civil servants and
employees, salaried staff) and the municipal sector's
(`/fr/secteur-communal/postes-ouverts/…`). Pages are `?b=0`, `?b=20`, …:
`?b=240` served 19 items (240 + 19 = 259), `?b=260` none. The walk stops on
the first page with no item or no `pagination-next`.

**THE RULES REFUSE `/*?*` TO EVERYONE AND RE-OPEN EXACTLY `/*?b=*`** — the
`public.lu` template (`adem-lu.md`). The pager is `?b=`, so the route is
allowed, certain; every filter (`?r=…`, `?q=…`) is refused, and the adapter
builds no other query. The open-posts page the card first read
(`/fr/postuler/postes-ouverts.html`) carries no advert because it is an
index of two sub-pages, not because a script draws the list.

THE RECORD, FROM THE LIST: the id (the number ending the URL — 252 of 259 —
or, when there is none, the last path segment), the title,
the sector (`state` or `municipal`), the ministry, the administration or
the commune, the deadline (dd/mm/yyyy → ISO), the pay group, the task, the
number of posts, the contract type, the nationality condition, the study
level, the job category, the status, the region. The `employer` is the
commune, else the administration, else the ministry when the administration
is only «Département ministériel».

THE ADVERTISEMENT (`ad`) adds the place («Lieu») and the text — «Qui
recrute ?», missions, profile, admission conditions, documents. **A named
person with an e-mail and a telephone sits in the side box «Plus
d'informations sur la fonction ?» and in the page's meta description: the
adapter reads neither**, and the main text still passes the scrub
(#1238/#1321). Applications go through MyGuichet.

Measured for #1438 (opened under #1379), 2026-12-07 11:13–11:20 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact, is_date
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "govjobs.public.lu"
BASE = "https://govjobs.public.lu"
SEARCH = BASE + "/fr/rechercher-parmi-offres-emploi.html"
PER_PAGE = 20
# the path keeps its case («…/employes/2026/B1/Novembre/…-540775.html»), and a few end without
# a number («…/20261127-employepourleservicetechnique.html», 7 of 259 on 2026-12-07)
AD_RE = re.compile(r"^https://govjobs\.public\.lu/(?:de|en|fr)/[A-Za-z0-9/._%-]+/([A-Za-z0-9._%-]+)\.html$")
NUM_RE = re.compile(r"-(\d+)$")
ITEM_RE = re.compile(r'<article class="article search-result search-result--job">(.*?)</article>', re.S)
STATED_RE = re.compile(r'search-meta-count">\s*(\d+)\s*résultat')

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 259 of
# the 259 items of the run of 2026-12-07 11:19 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[govjobs_lu] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "fr,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            raw = r.read()
            enc = (r.headers.get("Content-Encoding") or "").strip().lower()
            if enc in ("gzip", "x-gzip") or raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            return r.getcode(), decode_body(raw, r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", t)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    """Contacts out of a text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def th(n):
    return f"{n:,}".replace(",", " ")


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def pairs(block):
    """`<li><span>Label</span><b>Value</b></li>` and `<li>Label: value</li>`, labels without their colon."""
    out = {}
    for li in re.findall(r"<li[^>]*>(.*?)</li>", block, re.S):
        m = re.search(r"<span>\s*(.*?)\s*</span>\s*<b>(.*?)</b>", li, re.S)
        if m:
            k, v = text(m.group(1)), text(m.group(2))
        else:
            t = text(li) or ""
            if ":" not in t:
                continue
            k, v = (x.strip() for x in t.split(":", 1))
        if k:
            out.setdefault(k.rstrip(":").strip(), v)
    return out


def employer_of(p):
    org = p.get("Administration/Organisme")
    if p.get("Commune/Syndicat de communes"):
        return p["Commune/Syndicat de communes"]
    if org and org != "Département ministériel":
        return org
    return p.get("Ministère") or org


def to_int(v):
    return int(v) if v and v.strip().isdigit() else None


def key(url):
    """The number ending the last segment when there is one, else the whole segment."""
    m = AD_RE.match(url)
    if not m:
        return None
    n = NUM_RE.search(m.group(1))
    return n.group(1) if n else m.group(1)


def parse_items(body):
    out = []
    for art in ITEM_RE.findall(body):
        a = re.search(r'<a href="([^"]+)" itemprop="url">(.*?)</a>', art, re.S)
        if not a:
            continue
        url = urllib.parse.urljoin(BASE + "/", a.group(1).strip())
        ident = key(url)
        if not ident:
            continue
        p = pairs(art)
        group = next((p[k] for k in ("Groupe de traitement", "Groupe d'indemnité", "Groupe de salaire") if p.get(k)), None)
        out.append({
            "source": "govjobs_lu", "country": "LU", "ledger_id": f"govjobs_lu:{ident}", "id": ident,
            "url": url, "title": text(a.group(2)),
            "sector": "municipal" if "/secteur-communal/" in url else "state",
            "employer": employer_of(p),
            "ministry": p.get("Ministère"),
            "organisation": p.get("Administration/Organisme") or p.get("Commune/Syndicat de communes"),
            "deadline": iso(p.get("Date limite de candidature")),
            "pay_group": group,
            "task": p.get("Tâche"),
            "vacancies": to_int(p.get("Nombre de postes vacants")),
            "contract": p.get("Type de contrat"),
            "nationality": p.get("Nationalité"),
            "study_level": p.get("Niveau d'études"),
            "category": p.get("Catégorie de métiers"),
            "status": p.get("Statut"),
            "region": p.get("Région"),
        })
    return out


def cmd_list(a):
    rows, seen, raw, stated, b = [], set(), 0, None, 0
    while True:
        url = SEARCH if b == 0 else f"{SEARCH}?b={b}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if b else EXIT_BROKEN)
        items = parse_items(body)
        if b == 0:
            m = STATED_RE.search(body)
            stated = int(m.group(1)) if m else None
            if not items:
                die(empty_first_page("govjobs_lu", "", "post", where=url), EXIT_PARTIAL)
            if stated is None:
                note("page 1 states no «n résultat(s) trouvé(s)» — no witness this run.")
        if not items:
            break
        raw += len(items)
        for it in items:
            if it["id"] in seen:
                continue
            seen.add(it["id"])
            rows.append(it)
        if 'class="pagination-next"' not in body:
            break
        b += PER_PAGE
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    pages = b // PER_PAGE + 1
    note(f"{raw} item(s) over {pages} page(s); **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is not None:
        n = len(rows)
        if n == stated:
            note(f"{th(n)} emitted, the board states {th(stated)} — equal.")
        else:
            note(f"{th(n)} emitted, the board states {th(stated)} — {th(abs(stated - n))} "
                 + ("short" if stated > n else "more than it states") + ".")


def cmd_ad(a):
    url = a.url.strip()
    if url.startswith("//"):
        url = "https:" + url
    ident = key(url)
    if not ident:
        die(f"{a.url}: not a GovJobs advertisement address (https://govjobs.public.lu/fr/…/<slug>.html)")
    code, body = get(url)
    if code == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    h1 = re.search(r'<header class="page-title">\s*<h1>(.*?)</h1>', body, re.S)
    card = re.search(r'<div class="card-result">(.*?)</div>', body, re.S)
    if not h1 or not card:
        die(f"{url}: HTTP 200 and no title or no «Informations générales» card — the page changed shape.", EXIT_PARTIAL)
    p = pairs(card.group(1))
    # the main text runs from the card to the side column; the side box «Plus d'informations
    # sur la fonction ?» (a named person, an e-mail, a telephone) is in <aside>, never read
    start = card.end()
    end = body.find('<aside class="page-secondary"', start)
    main = body[start:end if end > 0 else body.find("</main>", start)]
    description, took = scrub(text(main))
    group = next((p[k] for k in ("Groupe de traitement", "Groupe d'indemnité", "Groupe de salaire") if p.get(k)), None)
    rec = {
        "source": "govjobs_lu", "country": "LU", "ledger_id": f"govjobs_lu:{ident}", "id": ident, "url": url,
        "title": text(h1.group(1)),
        "sector": "municipal" if "/secteur-communal/" in url else "state",
        "employer": employer_of(p),
        "ministry": p.get("Ministère"),
        "organisation": p.get("Administration/Organisme") or p.get("Commune/Syndicat de communes"),
        "place": p.get("Lieu"),
        "deadline": iso(p.get("Date limite de candidature")),
        "pay_group": group,
        "task": p.get("Tâche"),
        "vacancies": to_int(p.get("Nombre de postes vacants")),
        "contract": p.get("Type de contrat"),
        "nationality": p.get("Nationalité"),
        "category": p.get("Catégorie de métiers"),
        "status": p.get("Statut"),
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="GovJobs — the Luxembourg State's portal through its own search, ?b= pages (the one query its rules re-open); the board's «n résultat(s)» is the witness.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every open post — the search with no query, ?b=0, 20, 40 … until no next page")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one post, its card and its main text; the side box's contact is never read")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
