#!/usr/bin/env python3
"""Studyrama Emploi (`www.studyrama-emploi.com`, France) — student jobs, internships, first jobs.

  studyrama.py jobs [--limit N]

THE LIST IS A SEARCH STORED IN THE SESSION

The home page's own form `#form_offre` POSTs to `/home_offres.php` the fields
`a=recherche`, `id_chaine=2`, `mot_cle`, `contrat`, `fonction`, `region`, `sa`
(and a `f_handicap` CHECKBOX, unticked by default and so not sent). The answer
is a 302 to `home_offres.php?a=recherche&id_chaine=2&rech_id=<id>&page=1`; **the
search lives in the PHP session** — without its cookie each GET mints a new
`rech_id` and redirects again (2026-12-08). `jobs` posts the form's DEFAULTS —
every field empty or `0`, i.e. «all offers» — keeps the cookie, and reads the
pages: «**6452** offres correspondent à vos critères», twenty a page, `page=323`
the last (2026-12-08). The run reports what it read against that total.

EACH CARD

`<div class="resultat …">`: the recruiter (`.nom`, escaped three times:
«L&amp;amp;#039;ATELIER», unescaped until stable), the title (`a.intitule`), `.contrat`, `.localisation`
(«à Chartres (28)» → place and département), the handicap-friendly badge. The
record's `url` is `home_offre_detail.php?id_chaine=2&id_offre=<id>`, which opens
the offer WITHOUT a session (200, 2026-12-08); `rech_id`, `save_map` and `index`
are the session's and are dropped. No free text is carried, so no contact can be.

The rules: `User-Agent: *` with an EMPTY `Disallow:` (73 B); no `Crawl-delay`
for us. 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import http.cookiejar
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

HOST = "www.studyrama-emploi.com"
SEARCH = f"https://{HOST}/home_offres.php"
DETAIL = f"https://{HOST}/home_offre_detail.php?id_chaine=2&id_offre={{}}"
# the form's own fields at their own defaults — «all offers»; the unticked checkbox is not sent
FORM = {"a": "recherche", "id_chaine": "2", "mot_cle": "", "contrat": "0", "fonction": "0", "region": "0", "sa": "0"}
PAGE_SIZE = 20
TOTAL = re.compile(r"(\d[\d\s.]*)\s*offres? correspond")
RECH_ID = re.compile(r"[?&]rech_id=([0-9a-f]+)")
CARD_SPLIT = re.compile(r'<div class="resultat (?:pair|impair)[^"]*">')
NAME = re.compile(r'(?s)<div class="nom">(?:<a name="offre_(\d+)"></a>)?(.*?)</div>')
TITLE = re.compile(r'(?s)<a class="intitule[^"]*"[^>]*id_offre=(\d+)[^>]*>(.*?)</a>')
CONTRACT = re.compile(r'(?s)<span class="contrat">(.*?)</span>')
PLACE = re.compile(r'(?s)<span class="localisation">(.*?)</span>')
# «à Chartres (28)», «à Nice (6)» (a département written without its leading zero), «à Paris» (none)
WHERE = re.compile(r"^(?:à\s+)?(.*?)(?:\s*\((\w{1,3})\))?$")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1121: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every offer emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[studyrama] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None):
    """(code, final url, body). `data` is posted form-encoded; redirects follow with the session cookie."""
    gate(url)
    _PACE.wait()
    if data is not None:
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(wire_url(url), data=data, headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fr-FR,fr;q=0.9"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), r.geturl(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    for _ in range(4):   # the recruiter arrives escaped THREE times («L&amp;amp;#039;ATELIER»): until stable
        t = html_mod.unescape(s)
        if t == s:
            break
        s = t
    return re.sub(r"\s+", " ", s).strip()


def page_url(rech_id, n):
    return f"{SEARCH}?a=recherche&id_chaine=2&rech_id={rech_id}&page={n}"


def cards(page):
    out = []
    for body in CARD_SPLIT.split(page)[1:]:
        t = TITLE.search(body)
        if not t or not text(t.group(2)):
            out.append(None)
            continue
        oid = t.group(1)
        name, contract, place = NAME.search(body), CONTRACT.search(body), PLACE.search(body)
        where = WHERE.match(text(place.group(1))) if place else None
        out.append({
            "source": "studyrama", "country": "FR",
            "ledger_id": f"studyrama:{oid}", "id": oid, "url": DETAIL.format(oid),
            "title": text(t.group(2)),
            "employer": text(name.group(2)) if name else None,
            "contract": text(contract.group(1)) if contract else None,
            "location": where.group(1) if where else (text(place.group(1)) if place else None),
            "department": where.group(2) if where else None,
            "handicap_friendly": 'class="handicap"' in body,
        })
    return out


def cmd_jobs(a):
    code, final, page = fetch(SEARCH, FORM)
    rid = RECH_ID.search(final or "")
    if code != 200 or not rid:
        die(f"{SEARCH}: HTTP {code}, landed on {final!r} — the search did not open a result list.")
    t = TOTAL.search(text(page))
    if not t:
        die(f"{final}: no «N offres correspondent» — the page changed; a misreading, not an empty board.", EXIT_PARTIAL)
    total = int(re.sub(r"\D", "", t.group(1)))
    seen, emitted, bad, pages, failed, n = set(), 0, 0, 0, None, 1
    while True:
        if n > 1:
            code, _, page = fetch(page_url(rid.group(1), n))
            if code != 200:
                failed = f"page {n}: HTTP {code}"
                break
        pages += 1
        got = cards(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for rec in got:
            if rec is None:
                bad += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        if n * PAGE_SIZE >= total or (a.limit and emitted >= a.limit):
            break
        n += 1
    short = total - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the search states {total}; {len(seen)} distinct, {emitted} emitted, "
         f"{bad} card(s) unreadable" + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the search states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Studyrama Emploi's offers: the site's own search at its defaults, page by page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the default search states, page by page, against its total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
