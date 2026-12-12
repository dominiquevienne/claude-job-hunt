#!/usr/bin/env python3
"""GovernmentJobs (`www.governmentjobs.com`, NEOGOV, United States): jobs of states, counties and cities.
**Its rules refuse everything to everyone. Without the user's own `boards.governmentjobs.override_robots: true`,
this adapter requests nothing.**

  governmentjobs.py search --keyword "librarian" [--pages N] [--max-age DAYS] [--limit N]

THE RULES (#2086): `User-agent: *` / `Disallow: /`, read on 2026-12-09 and 2026-12-10. The owner decided on
2026-12-10 that the user may cross it, in their own name, after a disclaimer. The guard (`_robots.allowed`)
reads the key and prints what is crossed on every run.

**NEVER RUN BY THIS PROJECT.** No page of this host was requested to write this file. The shape comes from two
public programs, read on 2026-12-10: `JPetsis/jobscout` (`/jobs?keyword=…&page=N`, 20 server-rendered cards,
the link `a.job-details-link`; «verified live 2026-10-15», in its own words) and `kbwhodat/jobdrop` (each advert
page carries a schema.org `JobPosting`). So the first run is the first check: when an answer does not have that
shape, the run stops and says so. It guesses nothing.

THE ROUTE: the search pages for one keyword, then each advert. `--keyword` is required: with an empty one, the
same source says, the site serves a small featured list, which would look like the whole board.

WHAT IS EMITTED: an advert whose `validThrough` is today or later; with none, one posted at most `--max-age`
days ago (60). The search states no total that those sources name, so the run claims none.

ONE REFUSAL ENDS THE RUN: any answer but 200, 404 or 410, and any anti-bot challenge. No retry, no browser.
The advert's text is counted, never copied. E-mails and telephones are withheld from the emitted fields.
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

from _decode import decode_body
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, phone, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal  # #2273

BOARD = "governmentjobs"
HOST = "www.governmentjobs.com"
BASE = f"https://{HOST}"
PAGES = 2
CARD = re.compile(r'<a\b(?=[^>]*\bclass="[^"]*\bjob-details-link\b)(?=[^>]*\bhref="(/jobs/(\d+)[^"]*)")[^>]*>(.*?)</a>', re.S)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
CHALLENGE = re.compile(r"(?i)just a moment\.\.\.|cf-chl-|challenge-platform|captcha-delivery|g-recaptcha|px-captcha|_incapsula_")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "region", "contract", "salary_currency",
        "salary_min", "salary_max", "salary_unit", "posted", "closes", "description_chars", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


REFUSED = {"board": "governmentjobs-us", "host": "www.governmentjobs.com", "by": "terms", "clause": "«Prohibited Uses»",
           "says": "You must not: […] To use any “page-scrape”, “robot”, “spider” or other automatic device, program, algorithm or methodology, or any similar process, to access, acquire, copy or monitor any portion of the Services or any NEOGOV Content",
           "means": "no robot, spider or other automatic means may be used to access, acquire, copy or monitor any part of the site",
           "at": "https://www.governmentjobs.com/home/termsofuse", "read": "2026-12-12",
           "note": "its robots.txt also writes `Disallow: /` to everyone, so this board is read only when BOTH "
                   "`boards.governmentjobs-us.terms_acknowledged: true` and `boards.governmentjobs.override_robots: true` are written"}


def gate(url):
    """The guard, under this board's name: only the user's key can turn the written «no»."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), board=BOARD)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"board skipped, nothing requested — {HOST} writes `Disallow: /` to everyone. The key is yours to set, in your own "
            f"name: {a.get('override_available') or a['reason']}. See shared/setup.md 5h.", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)   # no delay is written; 5 s is ours, on a site that has said no


def fetch(url):
    """The body of a 200, or the end of the run: on a site read against its rules, the first refusal is the last request."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            code, body = r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        code, body = e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")
    return code, body


def answered(url, code, body):
    """404 and 410 are an advert that left. Anything else but 200, or a challenge, stops the run: no retry, no other way in."""
    if code in (404, 410):
        return False
    if code != 200:
        die(f"{url}: HTTP {code} — the site answered the question itself. The run stops here and is not retried.", EXIT_REFUSED)
    if CHALLENGE.search(body[:20000]):
        die(f"{url}: an anti-bot challenge. The run stops here; it is never worked around.", EXIT_REFUSED)
    return True


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip() or None


def scrub(s):
    return PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]",
                        MAIL_RE.sub("[e-mail withheld]", s)) if s else s


def day(s):
    try:
        return datetime.date.fromisoformat(str(s or "")[:10])
    except ValueError:
        return None


def emit(r):
    r["withheld_fields"] = taken(r)
    if withheld_a_contact(r["withheld_fields"]):
        r["contacts_withheld"] = True
    print(json.dumps({k: r[k] for k in KEEP if k in r}, ensure_ascii=False))


def cards(page):
    """(id, address, title) of each card, once; the address as the page writes it, without its query."""
    out = {}
    for href, ident, name in CARD.findall(page):
        out.setdefault(ident, (ident, BASE + htmlmod.unescape(href).split("?")[0].split("#")[0], text(name)))
    return list(out.values())


def record(ident, url, p):
    addr = one(one(p.get("jobLocation")).get("address"))
    pay = one(p.get("baseSalary"))
    value = one(pay.get("value"))
    posted, closes = day(p.get("datePosted")), day(p.get("validThrough"))
    kind = p.get("employmentType")
    return {"source": BOARD, "country": text(label(addr.get("addressCountry"))), "ledger_id": f"{BOARD}:{ident}", "id": ident, "url": url,
            "title": scrub(text(p.get("title"))), "employer": scrub(text(label(p.get("hiringOrganization")))),
            "location": scrub(text(addr.get("addressLocality"))), "region": text(label(addr.get("addressRegion"))),
            "contract": kind if isinstance(kind, list) else [kind] if kind else None, "salary_currency": pay.get("currency"),
            "salary_min": value.get("minValue"), "salary_max": value.get("maxValue"), "salary_unit": value.get("unitText"),
            "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
            "description_chars": len(text(p.get("description")) or "")}


def cmd_search(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    word = a.keyword.strip()
    if not word:
        die("--keyword is empty: the site then serves a small featured list, not the board")
    found, pages, ended = {}, 0, f"the sample of {a.pages} page(s) (`--pages`)"
    for n in range(1, a.pages + 1):
        url = f"{BASE}/jobs?keyword={urllib.parse.quote_plus(word)}" + (f"&page={n}" if n > 1 else "")
        code, body = get(url)
        if not answered(url, code, body):
            die(f"{url}: HTTP {code} — the search address this file was given is not the site's. Nothing is guessed; "
                f"tell the project (#2086).")
        rows = cards(body)
        if not rows and n == 1:
            die(f"{url}: HTTP 200 and no `job-details-link` ({len(body)} characters) — either no job for {word!r}, or the page is not "
                f"as described (this adapter was never run by its authors). Not read as «no job»; tell the project (#2086).", EXIT_PARTIAL)
        pages += 1
        new = [r for r in rows if r[0] not in found]
        if not new:
            ended = f"page {n}, which adds no new advert"
            break
        found.update((r[0], r) for r in new)
    n = dict.fromkeys(("emitted", "undated", "closed", "old", "gone", "bare", "held"), 0)
    for ident, url, _ in found.values():
        if a.limit and n["emitted"] >= a.limit:
            n["held"] += 1
            continue
        code, body = get(url)
        if not answered(url, code, body):
            n["gone"] += 1
            continue
        p = next((x for x in postings(body) if x.get("title")), None)
        if p is None:
            n["bare"] += 1
            if n["bare"] == 3 and not n["emitted"] + n["closed"] + n["old"]:
                die(f"{url}: the first 3 adverts carry no JobPosting — the pages are not as described. The run stops rather than "
                    f"read them all; tell the project (#2086).", EXIT_PARTIAL)
            continue
        r = record(ident, url, p)
        if r["closes"] and r["closes"] < today.isoformat():
            n["closed"] += 1
            continue
        if not r["closes"] and (not r["posted"] or r["posted"] < cut.isoformat()):
            n["old"] += 1
            continue
        n["undated"] += not r["closes"]
        n["emitted"] += 1
        emit(r)
    note(f"«{word}»: {pages} search page(s), {len(found)} distinct advert(s), ended at {ended}; the board's total is not read. "
         f"**{n['emitted']} emitted**, {n['undated']} of them without a closing date; {n['closed']} closed (`validThrough` past), "
         f"{n['old']} without a closing date and older than {a.max_age} days, {n['gone']} gone (404/410), {n['bare']} without a "
         f"JobPosting, {n['held']} not opened under --limit.")
    if n["bare"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="GovernmentJobs (NEOGOV, United States), for one keyword. The site refuses every robot in "
                                            "writing: nothing is requested without the user's own boards.governmentjobs.override_robots.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("search", help="the search pages for one keyword, then each advert")
    s_.add_argument("--keyword", required=True, help="what to search; never empty")
    s_.add_argument("--pages", type=int, default=PAGES, help=f"search pages to read, 20 adverts each (default {PAGES})")
    s_.add_argument("--max-age", type=int, default=60, help="an advert with no closing date is emitted only at most this many days old")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_search)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
