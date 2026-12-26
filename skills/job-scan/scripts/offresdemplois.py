#!/usr/bin/env python3
"""Offresdemplois.bj (Benin) — the latest offers on the board's home page (#2936).

  offresdemplois.py jobs [--limit N]

THE LIST IS THE HOME PAGE

`https://www.offresdemplois.bj/` states «Voir les offres par pays: Benin (13)» and shows
«Dernières offres d'emploi mises en ligne» as cards: `<div class="jbs-grid-usrs-block">` with
the title in `<h6>` (cut at about 45 characters, with «...»), «Publier le: DD/MM/YYYY», «Pays
de travail: <country>», «Date dépôt de dossier DD/MM/YYYY» and the link
`/liste_details/<hex id>`. No login, key or token.

Measured on the one reading of the home page (2026-12-25 17:26:50Z, the pilot's ruling of
2026-12-26: the root may serve as the list): «Benin (13)», 13 cards, 13 distinct links, every
card in Benin, closing dates 2026-12-25 to 2027-01-04. **No adapter run was made against the
host.**

A title cut by the page keeps its «...» and the record says `title_truncated: true`; the full
title is on the offer's page, which the adapter does not read. An offer whose closing date is
before today (UTC) is not emitted, and the summary counts it. `country` is BJ for «Benin»; any
other country is carried as `country_name`. An e-mail address or a telephone number in a title is
withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a card with no link or no title, or fewer cards than the per-country counts
add up to. A page with no card is a misreading, never an empty board.

The rules (2026-12-25): `robots.txt` is `User-agent: *` with an empty `Disallow:`. No
`Crawl-delay`, and a run makes one request. Terms: `none-found` — no terms page on the site or
by search (Q96: the adapter ships).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.offresdemplois.bj"
BASE = f"https://{HOST}"
LIST = f"{BASE}/"
SOURCE_NAME = "Offresdemplois.bj"

CARD_SPLIT = re.compile(r'(?=<div class="jbs-grid-usrs-block)')
TITLE = re.compile(r"<h6>(.*?)</h6>", re.S)
LINK = re.compile(r'href="(https://www\.offresdemplois\.bj/liste_details/([0-9a-f]+))"')
POSTED = re.compile(r"Publier le:\s*(\d{2})/(\d{2})/(\d{4})")
CLOSES = re.compile(r"Date dépôt de dossier\s*(\d{2})/(\d{2})/(\d{4})")
WHERE = re.compile(r"Pays de travail:\s*([^<]+?)\s*<")
PER_COUNTRY = re.compile(r'href="https://www\.offresdemplois\.bj/recherches/pays/[^"]+"[^>]*>\s*[^<(]+\((\d+)\)')
COUNTRIES = {"benin": "BJ", "bénin": "BJ"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every card of the home page, less those past their closing date.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[offresdemplois] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-BJ,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def dmy(m):
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def stated(html):
    counts = [int(n) for n in PER_COUNTRY.findall(html or "")]
    return sum(counts) if counts else None


def record(card):
    """One card → a record, or None when it has no link or no title."""
    lm, tm = LINK.search(card), TITLE.search(card)
    if not lm or not tm:
        return None
    title = scrub(text(tm.group(1)))
    if not title:
        return None
    wm = WHERE.search(card)
    where = text(wm.group(1)) if wm else None
    out = {
        "source": "offresdemplois",
        "country": COUNTRIES.get((where or "").lower()),
        "ledger_id": f"offresdemplois:{lm.group(2)}", "id": lm.group(2),
        "url": lm.group(1),
        "title": title,
        "title_truncated": title.endswith("..."),
        "employer": None,
        "posted": dmy(POSTED.search(card)),
        "closes": dmy(CLOSES.search(card)),
        "published_by": SOURCE_NAME,
    }
    if where and out["country"] is None:
        out["country_name"] = where
    return declare(out)


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    cards = CARD_SPLIT.split(body or "")[1:]
    if not cards:
        die(f"{LIST}: no offer card in {len(body or '')} characters — a misreading, not an empty board.",
            EXIT_PARTIAL)
    total = stated(body)
    partial, seen, unread, past, emitted = [], set(), 0, 0, 0
    for c in cards:
        r = record(c)
        if r is None:
            unread += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < today.isoformat():
            past += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    if unread:
        partial.append(f"{unread} card(s) with no link or no title")
    if total is not None and len(seen) < total:
        partial.append(f"{len(seen)} offer(s) on the page against {total} counted by country")
    note(f"{emitted} offer(s) emitted. {len(seen)} read against {total if total is not None else 'no'} counted "
         f"by country, {past} past their closing date (today {today.isoformat()}, UTC).")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Offresdemplois.bj (Benin): the latest offers on the home page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer on the home page whose closing date is not past")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
