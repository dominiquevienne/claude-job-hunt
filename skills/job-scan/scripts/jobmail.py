#!/usr/bin/env python3
"""Job Mail (South Africa) — the public list of job adverts on `www.jobmail.co.za` (#2913).

  jobmail.py jobs [--pages N] [--limit N]

THE LIST

`/jobs` is server-rendered HTML, newest first after a few sponsored cards. Each advert is a
`<div class="results-item tablinks" id="results-item-<id>">` holding the advert link
(`/jobs/<sector>/<sub>/<place>/<slug>-id-<id>`, with the title in its `<h3>`), the day it was
posted («26 December 2026»), the place, sometimes a salary line (`job-info`), and either
«Employer <name>» or «Recruiter <name>». The page names its next page in
`<link rel="next" href="https://www.jobmail.co.za/jobs/pageN"/>`; the adapter follows only that.
No login, key or token.

Measured 2026-12-26 on ONE list page, the only page fetched while building this adapter:
«19516 Jobs in South Africa and Abroad on Job Mail», 20 cards (4 sponsored, posted 09.11 to
19.12; 16 posted that day), 17 «Recruiter» and 3 «Employer», `rel="next"` naming `/jobs/page2`.
**No adapter run was made against the host.**

A DECLARED SAMPLE: at 20 a page the whole list is about 976 pages. A run reads the newest
`--pages` pages (default 10) and says how many ads that was against the total the site states;
reaching `--pages` is the sample, not a failure. A sponsored card that comes back on a later page
is read once.

`employer` is the name after «Employer»; after «Recruiter» it is the agency (`agency`), and the
client is not named. An e-mail address or a telephone number in a title is withheld and declared
(`contacts_withheld`). No description is carried.

PARTIAL (exit 6): a list page after the first that did not answer 200 or carried no card, or a
card with no title or no advert link. A first page with no card is a misreading, never an empty
board.

The rules (2026-12-25): `robots.txt` is `*` with `Allow: /`, refusing only `/setup-alerts/*` and
three named crawlers (MJ12bot, Baiduspider, AhrefsBot); `/jobs` and `/jobs/pageN` are permitted
with `certain: True`. No `Crawl-delay`: the 2 s are ours. Terms: `no-clause` (see the card).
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jobmail.co.za"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs"
DEFAULT_PAGES = 10
SOURCE_NAME = "Job Mail"

CARD_SPLIT = re.compile(r'(?=<div class="results-item tablinks")')
CARD_ID = re.compile(r'id="results-item-(\d+)"')
LINK = re.compile(r'href="(/jobs/[^"]+-id-(\d+))"[^>]*>\s*<h3>(.*?)</h3>', re.S)
POSTED = re.compile(r'<div class="job-posted">(.*?)</div>', re.S)
PLACE = re.compile(r'<div class="job-location">(.*?)</div>', re.S)
INFO = re.compile(r'<div class="job-info">(.*?)</div>', re.S)
WHO = re.compile(r'<span class="c-title">\s*(Employer|Recruiter)\s*</span>\s*<span[^>]*>(.*?)</span>', re.S)
NEXT = re.compile(r'<link rel="next" href="(https://www\.jobmail\.co\.za/jobs/page\d+)"')
TOTAL = re.compile(r'([\d][\d\s,]*)\s+Jobs in South Africa')

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# What a `jobs` run must produce to count as working: title, url, ledger_id on every advert
# emitted. **SCOPE: the newest --pages list pages (default 10 of about 976), not the board.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobmail] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en-ZA,en;q=0.9"})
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


# A salary line in rands («R18 000,00 - R20 000,00», «R 1 250 000 per annum») is kept whole: the
# phone scrubber would read «1 250 000» as a number to withhold. Any other line is scrubbed.
RANDS = re.compile(r"(?i)(?:negotiable|R\s?\d[\d\s,.]*(?:\s*-\s*R\s?\d[\d\s,.]*)?(?:\s+(?:per|p\.?)\s*\w+)?)")


def salary(s):
    s = text(s)
    if not s:
        return None
    return s if RANDS.fullmatch(s) else (scrub(s) or None)


def day(s):
    """«26 December 2026» → '2026-12-26', or None."""
    try:
        return datetime.datetime.strptime(text(s), "%d %B %Y").date().isoformat()
    except ValueError:
        return None


def stated(html):
    m = TOTAL.search(text(html))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def cards(html):
    """The card blocks of a list page, each cut at the next card."""
    return [c for c in CARD_SPLIT.split(html or "")[1:] if CARD_ID.search(c[:200])]


def record(card):
    """One card → a record, or None when it has no title or no advert link."""
    m = LINK.search(card)
    if not m:
        return None
    path, num, title = m.group(1), m.group(2), scrub(text(m.group(3)))
    if not title:
        return None
    who = WHO.search(card)
    role, name = (who.group(1), text(who.group(2))) if who else (None, None)
    pm, lm, im = POSTED.search(card), PLACE.search(card), INFO.search(card)
    return declare({
        "source": "jobmail",
        "country": "ZA",
        "ledger_id": f"jobmail:{num}", "id": num,
        "url": BASE + path,
        "title": title,
        "employer": (name or None) if role == "Employer" else None,
        "employer_named": role == "Employer" and bool(name),
        "agency": (name or None) if role == "Recruiter" else None,
        "location": text(lm.group(1)) or None if lm else None,
        "salary": salary(im.group(1)) if im else None,
        "posted": day(pm.group(1)) if pm else None,
        "sponsored": 'class="status sponsored"' in card[:1500],
        "published_by": SOURCE_NAME,
    })


def cmd_jobs(a, get=fetch):
    pages = a.pages or DEFAULT_PAGES
    seen, partial, total, unread, emitted, n, url = set(), [], None, 0, 0, 0, LIST
    while url:
        n += 1
        code, body = get(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}")
            partial.append(f"list page {n} answered {code}")
            break
        found = cards(body)
        if not found:
            if n == 1:
                die(f"{url}: no advert card in {len(body or '')} characters — a misreading, not an "
                    f"empty board.", EXIT_PARTIAL)
            partial.append(f"list page {n} carried no card")
            break
        if total is None:
            total = stated(body)
        for c in found:
            num = CARD_ID.search(c[:200]).group(1)
            if num in seen:
                continue
            seen.add(num)
            r = record(c)
            if r is None:
                unread += 1
                continue
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        if a.limit and emitted >= a.limit:
            break
        m = NEXT.search(body)
        url = m.group(1) if m and n < pages else None
    if unread:
        partial.append(f"{unread} card(s) with no title or no advert link")
    note(f"{emitted} advert(s) emitted. {len(seen)} read on {n} list page(s) — the newest, a "
         f"declared sample — against {total if total is not None else 'no'} stated by the site.")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Job Mail (South Africa): the newest public adverts.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts on the newest list pages")
    j.add_argument("--pages", type=int, help=f"list pages to read, newest first (default {DEFAULT_PAGES})")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
