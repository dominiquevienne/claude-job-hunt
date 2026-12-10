#!/usr/bin/env python3
"""Kommunaljobb (`www.kommunaljobb.no`, Norway): the municipalities' and counties' vacancies.

  kommunaljobb.py list [--limit N]

THE RULES (#2150): the group `*` refuses `/files/files/`, `/download/` and `/application-redirect/`. The
sitemap, `/jobs/` and `/job/…` are open. Every URL is guarded with `agents=("claude-user",)`. 2 s between
requests.

THE ROUTE: `sitemap.xml`, which `robots.txt` declares, names every advert (`/job/<id>/<slug>/`, 84 on
2026-12-10). The list `/jobs/` shows 20 and its «Vis mer» button has no address, so it is read once for the
total it states («84 ledige stillinger funnet») and nothing else. Each advert is opened once and its
`JobPosting` is read.

THE CLOSING DATE IS WRITTEN TWICE. «Søknadsfrist» is typed by the employer («19.01.2027»); `validThrough` is
the platform's and falls on the day AFTER the last one, at midnight or at any other hour
(«2027-01-20T00:00», «2027-01-04T14:41:21» for a typed «03.01.2027»), so its last day is the day before. The
typed one can be wrong by a year («17.01.2026» on an advert posted in December 2026) or be a word («Snarast»,
«Løpende»): a word is no conflict and `validThrough` stands.
When they differ the record carries both (`deadline_as_written`, `valid_through`), `deadline_conflict` is
true, the run names the advert, and the LATER of the two is `closes`, so a date typed a year too early never
closes an advert the platform still holds open. An advert past `closes` is counted, never emitted.

WHAT IS NEVER EMITTED: the advert's text, and the contact persons and telephones it ends with.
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
from _ldjson import one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.kommunaljobb.no"
BASE = f"https://{HOST}"
SITEMAP = BASE + "/sitemap.xml"
LIST = BASE + "/jobs/"
AD = re.compile(r"^https://www\.kommunaljobb\.no/job/(\d+)/([^/]*)/?$")
STATED = re.compile(r"(\d[\d\s\xa0]*?)\s*ledige stillinger funnet")
DEADLINE = re.compile(r">\s*Søknadsfrist\s*</h3>\s*<div[^>]*>(.*?)</div>", re.S)
OSLO = datetime.timezone(datetime.timedelta(hours=1))       # winter time; an hour early in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "region", "categories", "posted",
        "closes", "deadline_as_written", "valid_through", "deadline_conflict")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kommunaljobb] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "nb-NO,nb;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def written_day(s):
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s or "")
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError:
        return None


def last_day(stamp):
    """The last day `validThrough` covers: the day before its date, whatever its hour."""
    try:
        return datetime.date.fromisoformat((stamp or "")[:10]) - datetime.timedelta(days=1)
    except ValueError:
        return None


def closing(typed, valid):
    """(closes, conflict) out of the two dates the advert carries."""
    if not (typed and valid) or typed == valid:
        return typed or valid, False
    return max(typed, valid), True


def adverts(sitemap):
    out = {}
    for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", sitemap or "", re.S):
        m = AD.match(htmlmod.unescape(u))
        if m:
            out.setdefault(m.group(1), m.group(0))
    return out


def advert(page, ad_id, url):
    """The record of one advert page, or None when its JobPosting does not read."""
    p = next(iter(postings(page)), None)
    if not p or not p.get("title"):
        return None
    posted = (p.get("datePosted") or "")[:10] or None
    m = DEADLINE.search(page)
    typed = text(m.group(1)) if m else None
    day = written_day(typed)
    closes, conflict = closing(day, last_day(p.get("validThrough")))
    a = one(one(p.get("jobLocation") or {}).get("address") or {})
    cats = p.get("occupationalCategory") or []
    return {"source": "kommunaljobb", "country": "NO", "ledger_id": f"kommunaljobb:{ad_id}", "id": ad_id, "url": url,
            "title": text(p["title"]), "employer": text(one(p.get("hiringOrganization") or {}).get("name")) or None,
            "place": text(a.get("addressLocality")) or None, "region": text(a.get("addressRegion")) or None,
            "categories": [text(c) for c in ([cats] if isinstance(cats, str) else cats)] or None, "posted": posted,
            "closes": closes, "deadline_as_written": typed or None, "valid_through": p.get("validThrough") or None,
            "deadline_conflict": conflict}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(OSLO).date()
    code, body = get(SITEMAP)
    todo = adverts(body) if code == 200 else {}
    if not todo:
        die(f"{SITEMAP}: HTTP {code}, no advert — the sitemap changed; a misreading, not an empty board.", EXIT_PARTIAL)
    code, page = get(LIST)
    m = STATED.search(text(page)) if code == 200 else None
    stated = int(re.sub(r"\D", "", m.group(1))) if m else None
    emitted, closed, undated, unread, conflicts, not_opened = 0, 0, 0, [], [], 0
    for ad_id, url in sorted(todo.items(), key=lambda kv: -int(kv[0])):
        if a.limit and emitted >= a.limit:
            not_opened += 1
            continue
        code, page = get(url)
        rec = advert(page, ad_id, url) if code == 200 else None
        if rec is None:
            unread.append(ad_id)
            note(f"{url}: HTTP {code}, no JobPosting — not read, named here")
            continue
        if rec["deadline_conflict"]:
            conflicts.append(f"{ad_id} (typed {rec['deadline_as_written']}, validThrough {rec['valid_through']})")
        if rec["closes"] and rec["closes"] < today:
            closed += 1
            continue
        undated += rec["closes"] is None
        rec["closes"] = rec["closes"].isoformat() if rec["closes"] else None
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    note(f"the sitemap names {len(todo)} advert(s), the list states {stated if stated is not None else 'no readable total'}: "
         f"**{emitted} emitted**, {closed} past their closing date and set aside, {len(unread)} unread"
         + (f", {not_opened} not opened (--limit)" if not_opened else "") + f"; {undated} with no closing date.")
    if conflicts:
        note(f"{len(conflicts)} advert(s) whose two closing dates differ, both in the record: {'; '.join(conflicts)}")
    if unread:
        sys.exit(EXIT_PARTIAL)
    if not emitted:
        sys.exit(EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Kommunaljobb: every advert of the sitemap, opened once, one row per open advert.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the sitemap's adverts, 2 s apart (84 on 2026-12-10, about three minutes)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
