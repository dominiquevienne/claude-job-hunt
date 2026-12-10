#!/usr/bin/env python3
"""it-jobbank (`www.it-jobbank.dk`, «Computerworld it-jobbank»), Denmark: every advert its sitemap names,
read on the advert's own page.

  itjobbank.py list [--limit N] [--max-age 60] [--with-trainees]

THE RULES (read whole, 2026-12-10): `*` refuses `/api/`, `/c?` (the tracked link of each card), the list
with `page=`, `sort=`, `jobage=` or two parameters, and `/job/*?`. `/jobsoegning`, `/jobannonce/<id>/<slug>`
and the sitemaps are open. No `Crawl-delay`; 2 s between requests are ours. The two terms pages
(read 2026-12-10, quoted on the card) say nothing on automated access.

THE ROUTE. The list shows 25 adverts and its further pages are refused, so it is read ONCE, for the count it
states (`hitcount`, in the JSON the page carries). The adverts come from `/sitemap/googleforjobs.gz`, declared
by the rules through `/sitemap.gz`, then each one's `JobPosting`. One request per advert.

THE RECORD: id, title, employer, places, country, types, posted, closes. `closes` is `validThrough`, which is
**the last day the advert is shown**: the deadline where the employer set one, the end of the paid period
where applications are taken «as soon as possible» (the list calls both `lastdate`).

SET ASIDE: adverts the site types `INTERN` (placements for students) are trainee places, counted apart;
`--with-trainees` emits them, with `trainee: true`.

JOBINDEX. The site is built and owned by Jobindex (the footer links company 3873 of `www.jobindex.dk`, and the
pages load its scripts). The ids have the same form as the `tid` of `jobindex.py` («h1723898»), but no page read
names the advert on Jobindex: the overlap is NOT measured, no `same_as` is written, and the two are never summed.

The text is never emitted; a telephone or an e-mail in a title is withheld and said.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import postings
from _open import Open, add_max_age, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
import _withheld
from _withheld import withheld_a_contact

HOST = "www.it-jobbank.dk"
BASE = f"https://{HOST}"
LIST = BASE + "/jobsoegning"
SITEMAP = BASE + "/sitemap/googleforjobs.gz"
ADVERT = re.compile(r"^https://www\.it-jobbank\.dk/jobannonce/([a-z]\d+)/[^?#]*$")
HITS = re.compile(r'"hitcount"\s*:\s*(\d+)')

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Danish numbers are eight digits, whole or in the usual groups, with or without +45; any other country's is written
# with «+» or from its 0. A reference («8001-03-01-i-4», «MultiMAM-101309938», both served on 2026-12-10) is neither.
PHONE_RE = _withheld.phone(r"(?:(?:\+?45[\s.\-]?)?(?:\d{8}|\d{2}(?:[\s.\-]\d{2}){3}|\d{4}[\s.\-]\d{4}|\d{2} \d{3} \d{3}|\d{3} \d{2} \d{3})|\(?0\d(?:[\s().\-]?\d){6,10}|\+\d[\d\s().\-]{7,}\d)")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "places", "types", "trainee",
        "posted", "closes", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[itjobbank] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST:
        die(f"{url}: not this script's host", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(code, body); code 0 when the network gave no answer."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "da,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(s if isinstance(s, str) else "")).strip()


def scrub(s):
    """Contacts out of a title, and the names of what left."""
    took = []
    out = MAIL_RE.sub("[e-mail withheld]", s or "")
    if out != (s or ""):
        took.append("title:e-mail")
    cut = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", out)
    if cut != out:
        took.append("title:telephone")
    return cut or None, took


def listed(v):
    return v if isinstance(v, list) else [] if v in (None, "") else [v]


def record(tid, url, page):
    """The advert's record, or None when the page carries no JobPosting under this id."""
    jp = next((p for p in postings(page) if p.get("@type") == "JobPosting"
               and (p.get("identifier") or {}).get("value") == tid), None)
    if jp is None:
        return None
    places, countries = [], set()
    for loc in listed(jp.get("jobLocation")):
        addr = (loc or {}).get("address") or {}
        c = addr.get("addressCountry")
        countries.add((c.get("name") if isinstance(c, dict) else c) or None)
        where = text(addr.get("addressLocality")) or text(addr.get("addressRegion"))
        if where and where not in places:
            places.append(where)
    one = countries.pop() if len(countries) == 1 else None
    title, took = scrub(text(jp.get("title")))
    types = listed(jp.get("employmentType"))
    rec = {"source": "itjobbank", "country": one if one and re.fullmatch(r"[A-Z]{2}", one) else None,
           "ledger_id": f"itjobbank:{tid}", "id": tid, "url": url, "title": title,
           "employer": text((jp.get("hiringOrganization") or {}).get("name")) or None, "places": places,
           "types": types, "trainee": "INTERN" in types, "posted": str(jp.get("datePosted") or "")[:10] or None,
           "closes": str(jp.get("validThrough") or "")[:10] or None, "withheld_fields": took or None}
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    code, page = get(LIST)
    m = HITS.search(page) if code == 200 else None
    total = int(m.group(1)) if m else None
    code, body = get(SITEMAP)
    if code != 200:
        die(f"{SITEMAP}: HTTP {code} — the adverts cannot be listed.", EXIT_PARTIAL)
    urls, other = {}, 0
    for u in locs(body):
        hit = ADVERT.match(u)
        if hit:
            urls.setdefault(hit.group(1), u)
        else:
            other += 1
    if not urls:
        if total == 0 and not other:
            note("the sitemap names no advert and the list states 0: **0 emitted**, a real zero. 0 open today among the 0 read.")
            return
        die(f"{SITEMAP}: no advert address ({other} other address(es)), the list states {total} — the route changed; "
            f"a misreading, not an empty board.", EXIT_PARTIAL)
    o = Open(today or today_utc(), max_age=a.max_age)
    emitted = trainees = gone = held = nowhere = 0
    unread = []
    todo = list(urls.items())
    while todo:
        tid, url = todo.pop(0)
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        rec = record(tid, url, page) if code == 200 else None
        if rec is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, {'no JobPosting under this id' if code == 200 else 'not served'} — not read")
            if code in (401, 403, 429):     # a refusal is not asked again for every advert behind it
                unread += [u for _, u in todo]
                break
            continue
        if rec["trainee"]:
            trainees += 1
            if not a.with_trainees:
                continue
        if not o.keep(rec["closes"], rec["posted"]):
            continue
        if a.limit and emitted >= a.limit:
            held += 1
            continue
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
        nowhere += rec["country"] is None
    line = (f"{len(urls)} advert(s) in the sitemap, the list states {total if total is not None else 'no total'}; **{emitted} emitted** "
            f"({nowhere} with no country established); ")
    line += (f"{trainees} trainee place(s) (the site's type INTERN) read and let through by `--with-trainees`; " if a.with_trainees
             else f"{trainees} trainee place(s) set aside (the site's type INTERN); ")
    line += f"{gone} gone since the sitemap (HTTP 404 or 410); {o.said()}"
    if other:
        line += f" {other} address(es) of the sitemap are not adverts."
    if held:
        line += f" {held} open advert(s) not printed: stopped by `--limit`."
    note(line + " Not measured against `jobindex`: never sum the two.")
    if unread:
        note(f"PARTIAL: {len(unread)} advert(s) not read.")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="it-jobbank (Denmark): every advert its sitemap names, read on its own page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the sitemap, then each advert")
    s.add_argument("--limit", type=int, help="print at most N adverts; the rest are read and counted")
    s.add_argument("--with-trainees", action="store_true", help="emit trainee places too, marked `trainee`")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
