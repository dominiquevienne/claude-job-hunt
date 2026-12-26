#!/usr/bin/env python3
"""TonJob (DR Congo) — the public list of job offers on `tonjob.net/offres` (#2949).

  tonjob.py jobs [--limit N]

THE LIST

`/offres` is a Next.js page rendered on the server. It states «Offres d'emploi (N résultats)» and
renders each offer as `<article class="job-card">`: the offer link `/offres/<slug>` with the
title, the company link `/entreprises/<slug>`, a `job-meta` line («Kinshasa · CDD»), tags for
the country («RD Congo»), the contract (`tag tag-cdd`, `tag-stage`, `tag-consultant`…), the
place and the sector, and an expiry line in one of three forms: «Expire dans 5 jours · 31
décembre», «Expire demain · 27 décembre», «Expire le 28 janvier 2027». No pager at this size. No
login, key or token.

Measured 2026-12-26 on the one page fetched while building this adapter: «7 résultats», 7 cards,
7 offer links, all with a company, the country tag «RD Congo», a contract tag and an expiry line
(2026-12-27 to 2027-01-28). **No adapter run was made against the host.**

THE EXPIRY carries a year only in the «Expire le …» form. Otherwise the day and month are read
and the year is the one that puts the date between yesterday and a year from now (UTC; Kinshasa
is UTC+1), which is what the page's own «dans N jours» says. An offer whose expiry is before
today is not emitted, and the summary counts it.

`country` comes from the country tag («RD Congo» → CD); a tag the adapter does not know leaves it
null and carries the tag as `country_name`. No description is carried. An e-mail address or a
telephone number in a title is withheld and declared (`contacts_withheld`).

PARTIAL (exit 6): a card with no link or no title, or fewer cards than the page states (a pager
this adapter does not follow would show that way). A page with no card is a misreading, never an
empty board.

The rules (2026-12-25): `robots.txt` opens `/` and refuses `/admin/`, `/api/` and `/_next/`;
`/offres` is permitted with `certain: True`. No `Crawl-delay`, and a run makes one request.
Terms: `no-clause` (see the card).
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

HOST = "tonjob.net"
BASE = f"https://{HOST}"
LIST = f"{BASE}/offres"
SOURCE_NAME = "TonJob"

CARD = re.compile(r'<article class="job-card".*?</article>', re.S)
TITLE = re.compile(r'<a class="job-title-link" href="(/offres/[^"?#]+)">(.*?)</a>', re.S)
COMPANY = re.compile(r'<a class="job-company-link" href="/entreprises/[^"]*">(.*?)</a>', re.S)
TAG = re.compile(r'<span class="tag tag-([a-z-]+)">(.*?)</span>(?=<span class="tag|</div>)', re.S)
EXPIRY = re.compile(r'<div class="job-date">(.*?)</div>', re.S)
STATED = re.compile(r"Offres d.emploi\s*\(\s*(\d+)\s*résultats?\s*\)")
MONTHS = {m: i for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                                      "août", "septembre", "octobre", "novembre", "décembre"), 1)}
COUNTRY_TAGS = {"RD Congo": "CD", "Cameroun": "CM", "Tchad": "TD", "Côte d'Ivoire": "CI",
                "Sénégal": "SN", "Burkina Faso": "BF", "Mali": "ML", "Niger": "NE", "Togo": "TG",
                "Bénin": "BJ", "Burundi": "BI"}

# The DRC's plan has 7-digit numbers (#1829): a bare one is withheld.
PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d", seven=True)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every offer
# emitted. **SCOPE: every card of the one list page, less those whose expiry is past.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tonjob] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr-CD,fr;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    s = re.sub(r"<!--.*?-->", "", s or "", flags=re.S)
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def expiry(line, today):
    """The expiry line → 'YYYY-MM-DD', or None. A line with no year takes the year that puts the
    day between yesterday and a year from `today`."""
    m = re.search(r"(\d{1,2})(?:er)?\s+([a-zéû]+)(?:\s+(\d{4}))?\s*$", text(line).lower())
    if not m or m.group(2) not in MONTHS:
        return None
    d, mo = int(m.group(1)), MONTHS[m.group(2)]
    years = [int(m.group(3))] if m.group(3) else [today.year, today.year + 1]
    for y in years:
        try:
            day = datetime.date(y, mo, d)
        except ValueError:
            continue
        if m.group(3) or today - datetime.timedelta(days=1) <= day <= today + datetime.timedelta(days=366):
            return day.isoformat()
    return None


def stated(html):
    m = STATED.search(text(html))
    return int(m.group(1)) if m else None


def record(card, today):
    """One card → a record, or None when it has no link or no title."""
    m = TITLE.search(card)
    if not m:
        return None
    path, title = m.group(1), scrub(text(m.group(2)))
    if not title:
        return None
    tags = {k: text(v) for k, v in TAG.findall(card)}
    # The tag starts with the flag (two regional-indicator symbols): «🇨🇩 RD Congo».
    country_name = re.sub("[\U0001F1E6-\U0001F1FF]", "", tags.pop("country", None) or "").strip() or None
    place, sector = tags.pop("location", None), tags.pop("sector", None)
    contract = next(iter(tags.values()), None)
    cm, em = COMPANY.search(card), EXPIRY.search(card)
    company = text(cm.group(1)) if cm else None
    slug = path.rsplit("/", 1)[-1]
    out = {
        "source": "tonjob",
        "country": COUNTRY_TAGS.get(country_name),
        "ledger_id": f"tonjob:{slug}", "id": slug,
        "url": BASE + path,
        "title": title,
        "employer": scrub(company) or None,
        "location": (place or "").replace("📍", "").strip() or None,
        "contract": contract or None,
        "sector": sector or None,
        "closes": expiry(em.group(1), today) if em else None,
        "published_by": SOURCE_NAME,
    }
    if country_name and out["country"] is None:
        out["country_name"] = country_name
    return declare(out)


def cmd_jobs(a, get=fetch, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    cards = CARD.findall(body or "")
    if not cards:
        die(f"{LIST}: no offer card in {len(body or '')} characters — a misreading, not an empty "
            f"board.", EXIT_PARTIAL)
    total = stated(body)
    partial, seen, unread, past, emitted = [], set(), 0, 0, 0
    for c in cards:
        r = record(c, today)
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
    if total is not None and len(cards) < total:
        partial.append(f"{len(cards)} card(s) on the page against {total} stated")
    note(f"{emitted} offer(s) emitted. {len(seen)} read against {total if total is not None else 'no'} "
         f"stated, {past} past their expiry (today {today.isoformat()}, UTC).")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="TonJob (DR Congo): the public list of job offers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer on the list whose expiry is not past")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
