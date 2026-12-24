#!/usr/bin/env python3
"""NAV's official job-vacancy feed (`pam-stilling-feed.nav.no`, Norway) — the route NAV offers for its adverts, with the
user's own token (#2307).

  nav_feed.py list [--since YYYY-MM-DD] [--pages N] [--limit N]
  nav_feed.py ad --details <the `details` address a `list` row gives>

THE ROUTE NAV OFFERS. `arbeidsplassen.py` reads NAV's website, whose terms forbid robots without written consent (#2273).
NAV publishes the same adverts through a feed instead: «Anyone can use this API free of charge, but by doing so you agree
to the terms of use» (<https://navikt.github.io/pam-stilling-feed/>). The terms (<https://arbeidsplassen.nav.no/vilkar-api>,
read 2026-12-24) let a consumer republish and display the adverts «og/eller bruke dei til statistiske/analytiske formål»,
and bind it to remove an advert as soon as it is inactive, to update it when it changes, and to treat the personal data in
it lawfully. **This script talks to `pam-stilling-feed.nav.no` only — never to `arbeidsplassen.nav.no`**, and a test pins it.

THE TOKEN IS THE USER'S. Every request carries `Authorization: Bearer <token>`. The token is read from the environment
(`NAV_FEED_TOKEN`) or from `~/.nav.env`; it is never printed, never logged, never written into a record. Asking NAV for a
private token — and accepting its terms in writing — is the user's own act (e-mail to nav.team.arbeidsplassen@nav.no, as
the documentation says). NAV's public experiment token is never used here: it rotates, and it is NAV's, not the user's.

A FEED OF CHANGES, NOT A SEARCH. `GET /api/v1/feed` with `If-Modified-Since` returns a page of items and a `next_url`; each
change to an advert is a new item, and the last one carries the advert's current state (`ACTIVE` or `INACTIVE`). An advert
is never active for more than six months (the documentation), so `list` starts 183 days back unless `--since` says
otherwise, walks `next_url` until it is null (the end of the feed) or `--pages`, keeps the LAST state of each uuid, and
emits the active ones. The inactive ones are counted and named in the run's last line, so a ledger can drop them — the
terms' first obligation. No total is stated by the feed, and none is invented.

THE RECORD of `list` (the item's own `_feed_entry`): uuid, title, employer (`businessName`), municipality, last change,
status, and the advert's address on arbeidsplassen.no (`/stillinger/stilling/<uuid>`, printed, never fetched — the same key
`arbeidsplassen.py` and `helseogsosialjobb.py` use). `ad` reads one advert's details from the item's own `url` on the feed
host (emitted by `list` as `details`; no address is composed): title, employer and organisation number, work places (the street address dropped), published, expires, application
due, engagement type, extent, sector, positions, occupation categories, source, and the application link. **`contactList`
(names, e-mails, telephones) is never emitted**: it is named in `withheld_fields`, and `contacts_withheld` is set.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import email.utils
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
import _gated  # #1607: redirects follow only where the rules allow the target
from _robots import allowed as robots_allowed, full_path
from _secrets import get as secret_get
from _secrets import missing_note
from _ua import UA
from _withheld import present, withheld_a_contact

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "pam-stilling-feed.nav.no"
BASE = f"https://{HOST}"
FEED = "/api/v1/feed"
SITE = "https://arbeidsplassen.nav.no/stillinger/stilling/"   # printed as the advert's address, never fetched
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
WINDOW_DAYS = 183
API_PATH = re.compile(r"/api/v1/feed(?:entry)?(?:/[A-Za-z0-9_-]{1,80})?")   # the feed, its pages, its entries — nothing else
CONTACT = {"contact:name": [("contactList", "name")], "contact:email": [("contactList", "email")],
           "contact:phone": [("contactList", "phone")]}

_PACE = Pace(HOST, own=1.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[nav-feed] {msg}", file=sys.stderr)


def token():
    t = secret_get("NAV_FEED_TOKEN", "nav")
    if not t:
        die(missing_note(["NAV_FEED_TOKEN"], "nav", "NAV's job-vacancy feed",
                         "a private token from NAV: e-mail nav.team.arbeidsplassen@nav.no with your identifier, contact "
                         "e-mail, telephone, contact person and a written acceptance of https://arbeidsplassen.nav.no/vilkar-api"),
            EXIT_REFUSED)
    return t


def feed_url(path):
    """An address on the feed host, from a path the feed itself gave — or None. Nothing else is ever asked."""
    u = urllib.parse.urljoin(BASE + "/", path or "")
    p = urllib.parse.urlsplit(u)
    if p.scheme != "https" or p.netloc != HOST or p.query or p.fragment or not API_PATH.fullmatch(p.path):
        return None
    return u


def get_json(url, tok, since=None):
    """`(status, json or None)` for an address on the feed host; anything else is refused before sending."""
    parts = urllib.parse.urlsplit(url or "")
    host = (parts.hostname or "").lower()
    if host != HOST and (host == "nav.no" or host.endswith(".nav.no")):
        # NAV's other hosts (arbeidsplassen.nav.no above all) are asked NOTHING, not even their rules
        die(f"{url}: a NAV host other than {HOST} — never sent (this tool asks nothing of arbeidsplassen.nav.no)",
            EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    u = feed_url(url)
    if u is None or u != url:
        die(f"{url}: not an address of {HOST}'s API — never sent", EXIT_REFUSED)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept": "application/json", "Authorization": f"Bearer {tok}"}
    if since is not None:
        headers["If-Modified-Since"] = email.utils.format_datetime(since, usegmt=True)
    req = urllib.request.Request(url, headers=headers)
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), json.loads(decode_body(r.read(), r.headers)[0])
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError, ValueError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def refused(code, url):
    if code in (401, 403):
        die(f"{url}: HTTP {code} — the feed refused the token. It is read from NAV_FEED_TOKEN or ~/.nav.env and never "
            f"printed; ask NAV for a new one if it was revoked.", EXIT_REFUSED)
    die(f"{url}: HTTP {code}")


def row(item):
    """The `_feed_entry` of an item as a record, or None when it lacks a uuid, a status or a title."""
    e = item.get("_feed_entry") or {}
    uuid, status = e.get("uuid"), e.get("status")
    if not (isinstance(uuid, str) and UUID.fullmatch(uuid) and status in ("ACTIVE", "INACTIVE")):
        return None
    title = (e.get("title") or item.get("title") or "").strip() or None
    return {"source": "nav-feed", "ledger_id": f"arbeidsplassen:{uuid}", "id": uuid, "url": SITE + uuid,
            "title": title, "employer": (e.get("businessName") or "").strip() or None,
            "place": (e.get("municipal") or "").strip() or None, "changed": e.get("sistEndret") or item.get("date_modified"),
            "status": status, "details": feed_url(item.get("url")), "country": "NO"}


def cmd_list(a, get=None, tok=None):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    tok = tok or token()
    get = get or get_json
    since = dt.datetime.combine(a.since, dt.time(), dt.timezone.utc) if a.since else \
        dt.datetime.now(dt.timezone.utc).replace(microsecond=0) - dt.timedelta(days=WINDOW_DAYS)
    last, broken, n, url, why = {}, 0, 0, BASE + FEED, None
    while True:
        n += 1
        code, page = get(url, tok, since if n == 1 else None)
        if code != 200 or not isinstance(page, dict):
            refused(code, url)
        for item in page.get("items") or []:
            r = row(item)
            if r is None:
                broken += 1
            else:
                last[r["id"]] = r        # each change is a new entry: the last one is the advert's state
        nxt = page.get("next_url")
        if not nxt:
            why = "the end of the feed (next_url is null)"
            break
        if n >= a.pages:
            why = f"--pages {a.pages}"
            break
        url = feed_url(nxt)
        if url is None:
            die(f"next_url {nxt!r} does not point at {HOST}'s API — not followed")
    active = [r for r in last.values() if r["status"] == "ACTIVE" and r["title"]]
    gone = sum(1 for r in last.values() if r["status"] == "INACTIVE")
    for r in active[:a.limit] if a.limit else active:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(active)} active advert(s), {gone} inactive (to be removed wherever they were shown — NAV's terms), from "
         f"{len(last)} distinct uuid(s) changed since {since.date().isoformat()}, over {n} page(s); stopped at {why}; "
         f"the feed states no total" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} item(s) did not read (no uuid, or a status other than ACTIVE/INACTIVE).")
        sys.exit(EXIT_PARTIAL)


def place_of(w):
    return {k: w.get(k) for k in ("city", "municipal", "county", "postalCode", "country")}    # the street address is dropped


def detail(entry, uuid):
    j = entry.get("json") or {}
    if j.get("uuid") != uuid:
        return None
    emp = j.get("employer") or {}
    r = {"source": "nav-feed", "ledger_id": f"arbeidsplassen:{uuid}", "id": uuid, "url": SITE + uuid,
         "status": entry.get("status"), "title": j.get("title"), "job_title": j.get("jobtitle"),
         "employer": emp.get("name"), "orgnr": emp.get("orgnr"),
         "places": [place_of(w) for w in j.get("workLocations") or [] if isinstance(w, dict)],
         "published": j.get("published"), "expires": j.get("expires"), "application_due": j.get("applicationDue"),
         "engagement": j.get("engagementtype"), "extent": j.get("extent"), "sector": j.get("sector"),
         "positions": j.get("positioncount"), "start": j.get("starttime"), "source_system": j.get("source"),
         "occupations": [c for c in j.get("occupationCategories") or [] if isinstance(c, dict)],
         "application_url": j.get("applicationUrl"), "description": j.get("description"), "country": "NO", "language": "no"}
    held = present(j, {**CONTACT, "premises:street": [("workLocations", "address")]})
    r["withheld_fields"] = held or None
    if withheld_a_contact(held):
        r["contacts_withheld"] = True
    return r


def cmd_ad(a, get=None, tok=None):
    url = feed_url(a.details)
    if url is None or url != a.details:
        die(f"{a.details!r}: not an address of {HOST}'s API — give the `details` a `list` row printed.", EXIT_REFUSED)
    m = UUID.search(urllib.parse.urlsplit(url).path)
    tok = tok or token()
    get = get or get_json
    code, entry = get(url, tok, None)
    if code != 200 or not isinstance(entry, dict):
        refused(code, url)
    uuid = entry.get("uuid")
    r = detail(entry, uuid) if isinstance(uuid, str) and UUID.fullmatch(uuid) and (m is None or m.group(0) == uuid) else None
    if r is None:
        die(f"{url}: the entry carries another uuid, or none — not read.", EXIT_PARTIAL)
    print(json.dumps(r, ensure_ascii=False))
    if r["status"] != "ACTIVE":
        note(f"{uuid} is {r['status']}: NAV's terms ask that it be removed wherever it was shown.")


def main():
    p = argparse.ArgumentParser(description="Norway, NAV's official job-vacancy feed (the user's own token).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the active adverts changed in the window, from the feed")
    s_.add_argument("--since", type=dt.date.fromisoformat, help=f"start of the window (default: {WINDOW_DAYS} days back)")
    s_.add_argument("--pages", type=int, default=200, help="stop after this many feed pages (default 200)")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one advert's details, from the feed host")
    d.add_argument("--details", required=True, help="the `details` address of a `list` row")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
