#!/usr/bin/env python3
"""BETA Conseils (`beta.mr`, Mauritania) — the two recruitment lists its site renders, one page each.

  beta.py jobs [--limit N]

THE SITE (#2569): «Premier portail de recrutement et d'informations économiques en Mauritanie», launched in
1999. `/` links its sections as `/beta/liste_offres/<n>`: **1 «Offres d'emploi», 2 «Consultants»**; 3 to 7
are calls for tenders, consultations, expressions of interest and notices, and are **never read**.

THE LISTS: each list is ONE server-rendered page, no pager (2026-12-20: 31 job cards, 5 consultant cards).
A card holds the employer or project (`post-card-content`), the title (`post-card-heading`), a deadline in
French («25 décembre 2026», after `fa-clock`) and a place (after `fa-map-marker-alt`). Its link is either
`/beta/offre/<slug>/<id>` or `/beta/annonces_specials/<id>`: both are kept, and the id says which.
Only cards whose deadline is today or later (UTC, which is Mauritania's time) are emitted; past ones are
counted. A pager link on a list, a card with no id or title, or an unreadable deadline makes the run partial.

THE RULES (2026-12-20): `User-agent: *` with an empty `Disallow:`. THE TERMS: `/` and `/beta/beta_mr` link
none (`none-found`). No advert page is opened; no description and no contact are carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmllib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "beta.mr"
BASE = f"https://{HOST}"
LISTS = ((1, "job"), (2, "consultancy"))   # the two recruitment lists `/` links; 3–7 are tenders and notices
URLS = {f"{BASE}/beta/liste_offres/{n}" for n, _ in LISTS}

CARD_RE = re.compile(r'<div class="card post-card(.*?)(?=<div class="card post-card|<footer|\Z)', re.S)
LINK_RE = re.compile(r'href="https://beta\.mr/beta/(offre/[^"/]+|annonces_specials)/(\d+)"')
EMPLOYER_RE = re.compile(r'class="post-card-content[^"]*"[^>]*>(.*?)</div>', re.S)
TITLE_RE = re.compile(r'class="post-card-heading[^"]*"[^>]*>(.*?)</div>', re.S)
DEADLINE_RE = re.compile(r'fa-clock"></i>\s*([^<]+?)\s*<')
PLACE_RE = re.compile(r'fa-map-marker-alt"></i>\s*([^<]*?)\s*<')
PAGER_RE = re.compile(r'href="[^"]*liste_offres/\d+[^"]*[?&]page=\d+')
MONTHS = {m: i for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                      "septembre", "octobre", "novembre", "décembre"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every row of the run of
# 2026-12-20. **SCOPE: the job and consultant lists, each one page; tenders are not read.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes", "employer"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[beta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    if url not in URLS:
        die(f"{url}: not one of the two recruitment lists — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def french_date(s):
    m = re.fullmatch(r"(\d{1,2})(?:er)?\s+(\S+)\s+(\d{4})", text(s).lower())
    if not m or m.group(2) not in MONTHS:
        return None
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))).isoformat()
    except ValueError:
        return None


def cards(page, kind):
    """Each card's record, or None for a card whose id or title cannot be read."""
    out = []
    for block in CARD_RE.findall(page or ""):
        link, title = LINK_RE.search(block), TITLE_RE.search(block)
        if not link or not title or not text(title.group(1)):
            out.append(None)
            continue
        e, d, p = EMPLOYER_RE.search(block), DEADLINE_RE.search(block), PLACE_RE.search(block)
        jid = link.group(2)
        out.append({"source": "beta", "country": "MR", "ledger_id": f"beta:{jid}", "id": jid,
                    "url": f"{BASE}/beta/{link.group(1)}/{jid}", "title": text(title.group(1)),
                    "employer": (text(e.group(1)) if e else "") or None, "place": (text(p.group(1)) if p else "") or None,
                    "closes": french_date(d.group(1)) if d else None, "deadline_as_shown": text(d.group(1)) if d else None,
                    "consultancy": kind == "consultancy"})
    return out


def cmd_jobs(a, get=fetch, today=None):
    today = (today or datetime.datetime.now(datetime.timezone.utc).date()).isoformat()
    seen, emitted, past, unread, notes = set(), 0, 0, 0, []
    for n, kind in LISTS:
        url = f"{BASE}/beta/liste_offres/{n}"
        code, page = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        got = cards(page, kind)
        if not got:
            die(f"{url}: no card read — the page changed shape; a misreading, not an empty board.")
        if PAGER_RE.search(page):
            notes.append(f"{url} now writes a pager, which this adapter does not follow")
        for r in got:
            if r is None or not r["closes"]:
                unread += 1
                continue
            if r["closes"] < today:
                past += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if not a.limit or emitted < a.limit:
                print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        note(f"liste_offres/{n} ({kind}): {len(got)} card(s) on its one page")
    note(f"**{emitted} open** (deadline {today} or later), {past} past their own deadline, {unread} unread"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + " — the lists state no total; tenders are not read.")
    if unread:
        notes.append(f"{unread} card(s) with no readable id, title or deadline")
    if notes:
        note("PARTIAL: " + "; ".join(notes) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="BETA Conseils (Mauritania): the job and consultant lists, one server-rendered page each; tenders are never read.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="every open job and consultancy the two lists carry")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
