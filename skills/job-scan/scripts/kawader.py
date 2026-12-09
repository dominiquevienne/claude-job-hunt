#!/usr/bin/env python3
"""Kawader (`kawader.tamkeen.bh`, Tamkeen's ICT jobs portal, Bahrain): the adverts the root
shows under «Latest Openings», each read on its own page. **Never `job-search`.**

  kawader.py list [--limit N]

THE RULES (#1971): a Bayt white-label with a `robots.txt` on Bayt's template. `*` allows `/` and
`/en/bahrain/jobs/<slug>-<id>/` (token `claude-user`) and refuses `/*/job-search/` and
`/*/job-search-results/?`. The pilot's scope: **the root and the adverts, never job-search**.
Every URL is guarded with `agents=("claude-user",)`.

THE ROUTE

The root links its adverts `/en/bahrain/jobs/<slug>-<id>/` (9 on 2026-12-09). They are what the
operator chooses to show, not a market: **there is no count to compare**, and the run line says
so. Each advert page carries a JSON-LD `JobPosting`; the record comes from it: title, employer
(`hiringOrganization.name`, «Confidential Company» when hidden), country and locality,
`validThrough` (`closes`). An advert past its `validThrough` is not emitted. **`description` is
never emitted** (#75): only `KEEP` leaves.

NO `same_as` TO BAYT — WHY

The ids (1100…) look like Bayt's, and the issue asks for `same_as: bayt:<id>` **when the id is
Bayt's**. Nothing the adapter reads establishes it: the advert page's canonical is Kawader's own,
`identifier.value` is `<id>_en` with no issuer, and `bayt.com` appears only in the copyright line
and a tracking comment (2026-12-09). A look-alike id is not an attestation, so no `same_as` is
emitted; the run line says so. 2 s between requests.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "kawader.tamkeen.bh"
BASE = f"https://{HOST}"
ADVERT = re.compile(r'href="(?:https://kawader\.tamkeen\.bh)?(/en/bahrain/jobs/[^"/?]+-(\d+)/)"')
LDJSON = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "locality", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kawader] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if "/job-search" in parts.path:
        die(f"{url}: job-search is out of scope (#1971), never asked.", EXIT_REFUSED)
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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def adverts(root):
    out = []
    for path, jid in ADVERT.findall(root):
        if jid not in [j for _, j in out]:
            out.append((path, jid))
    return out


def posting(page):
    for block in LDJSON.findall(page):
        # The site writes `\'` inside its JSON (6 of 9 adverts on 2026-12-09), an escape JSON does not
        # have; only that sequence is repaired, and only when its backslash is not itself escaped.
        block = re.sub(r"(?<!\\)((?:\\\\)*)\\'", r"\1'", block)
        try:
            d = json.loads(block, strict=False)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def record(d, jid, path):
    org = d.get("hiringOrganization") if isinstance(d.get("hiringOrganization"), dict) else {}
    loc = d.get("jobLocation") if isinstance(d.get("jobLocation"), dict) else {}
    addr = loc.get("address") if isinstance(loc.get("address"), dict) else {}
    clean = lambda v: re.sub(r"\s+", " ", htmlmod.unescape(v or "")).strip() or None
    return {"source": "kawader", "country": "BH", "ledger_id": f"kawader:{jid}", "id": jid, "url": BASE + path,
            "title": clean(d.get("title")), "employer": clean(org.get("name")),
            "locality": clean(addr.get("addressLocality")) or clean(addr.get("addressRegion")),
            "closes": clean(d.get("validThrough"))}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = (today or datetime.date.today()).isoformat()
    code, root = get(BASE + "/")
    found = adverts(root) if code == 200 else []
    if not found:
        die(f"{BASE}/: HTTP {code}, no advert linked — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    emitted, expired, unread = 0, 0, []
    for path, jid in found:
        code, page = get(BASE + path)
        d = posting(page) if code == 200 else None
        if not d:
            unread.append(path)
            note(f"{path}: HTTP {code}, no JobPosting — not read, named here")
            continue
        rec = record(d, jid, path)
        if rec["closes"] and rec["closes"] < today:
            expired += 1
            continue
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
        if a.limit and emitted >= a.limit:
            break
    note(f"the root shows {len(found)} advert(s) — what the operator chooses to show, no count to compare; "
         f"{len(unread)} unread, {expired} past validThrough; **{emitted} emitted**. No `same_as` to Bayt: "
         "nothing read establishes that an id is Bayt's. job-search is never asked.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Kawader (Tamkeen, Bahrain): the adverts the root shows, never job-search.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the root's adverts")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
