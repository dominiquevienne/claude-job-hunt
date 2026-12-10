#!/usr/bin/env python3
"""ADEM JobBoard (`adem.public.lu`, Luxembourg): the public employment service's vacancies — a
route the site REFUSES IN WRITING, taken only under the user's own `boards.adem.override_robots: true`.

  adem.py list [--limit N] [--max-age 60]

THE RULES (#1423, read 2026-12-10): `Disallow: /*?*` in the group `*`, with only `/*?b=*` reopened.
The page `/en/jobboard.html` is open; the one address its list loads from carries a query string
(`/ctie/jobboard?id=…`), so it is refused to everyone, a browser tab included. Without the key this
adapter requests nothing and exits 7, naming the rule and the key to write. With it, `_robots.allowed()`
prints what is crossed, and `checked_run.py disclaimers` carries it into the scan report.

**NEVER RUN AGAINST THE REFUSED PATH.** No session of this project has requested it (pilot,
2026-12-10). The route and the shape below are read in what the site publishes and allows: the
page's `data-config` and the component's own code (`jobboard.249874ee.js`, 2026-12-10 08:01:15Z).
The first real run checks the answer against that shape, and stops and says so if it differs.

THE ROUTE — two requests: the page, for its `endpoint`; then that endpoint, exactly as the page
writes it, with `Accept: application/x-ndjson`. The component receives the whole list in one stream:
a line `{"type":"meta","total":N}`, then lines `{"type":"items","items":[…]}`. Paging is done in the
page, not on the server.

THE RECORD — the names the component reads: `ref`, `title`, `offerType`, `employer`, `commune`,
`canton`, `domain`, `contract`, `duration`, `time`, `hours`, `languages`, `publicationDate`. `url` is
the address the component builds for an advert: `/en/jobboard/offre/<title>-<ref>.html`. An employer
the board hides is None. No deadline is served: past `--max-age` days (60) an advert is counted, not
emitted. `country` is `LU` where the canton is one of Luxembourg's twelve, else None.

No contact is in the list. The advert's own service (`/ctie/jobboard/offer`, where the application
details are) is never called. First refusal or challenge: the run stops.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

BOARD = "adem"
HOST = "adem.public.lu"
BASE = f"https://{HOST}"
PAGE = BASE + "/en/jobboard.html"
DATA = "/ctie/jobboard"
CONFIG = re.compile(r'class="cmp-jobboard" data-config="([^"]+)"')
ENDPOINT = re.compile(re.escape(DATA) + r"\?id=[A-Za-z0-9+/=_%-]+")
CANTONS = {"capellen", "clervaux", "diekirch", "echternach", "esch-sur-alzette", "grevenmacher", "luxembourg", "mersch",
           "redange", "remich", "vianden", "wiltz"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "canton", "domain", "contract",
        "duration", "work_time", "hours", "languages", "offer_type", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def gate(url):
    """The rules first, under this board's name: the user's key, and only it, turns the written «no»."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",), board=BOARD)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: refused in writing — {HOST} writes `Disallow: {a.get('rule')}` for every client, and the list of this board "
            f"is behind it. **This adapter requested nothing.** The one exit is yours to take, in your own name: "
            f"`boards.{BOARD}.override_robots: true` in config.yml. See shared/setup.md 5h and shared/robots-policy.md; the address "
            f"that would get blocked is yours.", EXIT_REFUSED)
    if parts.netloc != HOST or (url != PAGE and not (parts.path == DATA and parts.query.startswith("id="))):
        die(f"{url}: neither the board's page nor the list it declares — never sent", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url, accept="text/html"):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "en,fr;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}", EXIT_PARTIAL)


def text(v):
    return re.sub(r"\s+", " ", v).strip() or None if isinstance(v, str) else None


def endpoint(page):
    """The list's address as the page declares it, or None."""
    m = CONFIG.search(page or "")
    try:
        got = json.loads(htmlmod.unescape(m.group(1))).get("endpoint") if m else None
    except (ValueError, AttributeError):
        got = None
    return got if isinstance(got, str) and ENDPOINT.fullmatch(got) else None


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower().strip()


def advert_url(ref, title):
    """The component's own address for an advert: the title folded to 80 characters, then the reference."""
    for a, b in (("œ", "oe"), ("Œ", "oe"), ("æ", "ae"), ("Æ", "ae"), ("ß", "ss")):
        title = title.replace(a, b)
    slug = re.sub(r"[^a-z0-9]+", "-", fold(title)).strip("-")[:80].strip("-")
    return f"{BASE}/en/jobboard/offre/{slug + '-' if slug else ''}{ref}.html"


def day(v):
    try:
        return datetime.date.fromisoformat(v) if isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", v) else None
    except ValueError:
        return None


def record(x):
    ref, title, canton, posted = str(x.get("ref") or "").strip(), text(x.get("title")), text(x.get("canton")), day(x.get("publicationDate"))
    if not re.fullmatch(r"\d{1,12}", ref) or not title:
        return None
    hours = x.get("hours")
    return {"source": BOARD, "country": "LU" if fold(canton or "") in CANTONS else None, "ledger_id": f"{BOARD}:{ref}", "id": ref,
            "url": advert_url(ref, title), "title": title, "employer": text(x.get("employer")), "place": text(x.get("commune")),
            "canton": canton, "domain": text(x.get("domain")), "contract": text(x.get("contract")), "duration": text(x.get("duration")),
            "work_time": text(x.get("time")), "hours": hours if isinstance(hours, (int, float)) and hours else None,
            "languages": [t for t in (text(v) for v in x.get("languages") or []) if t] or None, "offer_type": text(x.get("offerType")),
            "posted": posted.isoformat() if posted else None}


def stream(body):
    """`(total, items, lines not read)` of the list's stream. `total` is None when no meta line states it."""
    total, items, unread = None, [], 0
    for line in body.splitlines():
        if not line.strip():
            continue
        try:
            x = json.loads(line)
        except ValueError:
            x = None
        if isinstance(x, dict) and x.get("type") == "meta" and isinstance(x.get("total"), int):
            total = x["total"]
        elif isinstance(x, dict) and x.get("type") == "items" and isinstance(x.get("items"), list):
            items += x["items"]
        else:
            unread += 1
    return total, items, unread


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    gate(f"{BASE}{DATA}?id=")   # before any request: without the key, nothing at all is sent
    code, page = get(PAGE)
    where = endpoint(page) if code == 200 else None
    if not where:
        die(f"{PAGE}: HTTP {code}, no `{DATA}?id=…` in the component's configuration — the page changed; the list was not asked.", EXIT_PARTIAL)
    code, body = get(BASE + where, accept="application/x-ndjson")
    if code in (401, 403, 429):
        die(f"{BASE}{DATA}: HTTP {code} — the host answers the run directly. Stopped: no retry, no other route.", EXIT_REFUSED)
    total, items, unread = stream(body) if code == 200 else (None, [], 0)
    recs = [record(x) if isinstance(x, dict) else None for x in items]
    if code != 200 or total is None or (total and not any(recs)):
        die(f"{BASE}{DATA}: HTTP {code}, {len(body)} characters, total {total}, {len(items)} item(s), {sum(map(bool, recs))} with a "
            f"reference and a title — **not the shape the page's own code reads**. This route had never been run by this project: report "
            f"it with `board-request`; a misreading, not an empty board.", EXIT_PARTIAL)
    n = dict.fromkeys(("emitted", "old", "undated", "repeats", "hidden", "nocountry"), 0)
    seen, stop = set(), ""
    for r in filter(None, recs):
        if r["id"] in seen:
            n["repeats"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            stop = f" Stopped by --limit {a.limit}."
            break
        seen.add(r["id"])
        if r["posted"] and r["posted"] < cut:
            n["old"] += 1
            continue
        n["undated"] += r["posted"] is None
        n["hidden"] += r["employer"] is None
        n["nocountry"] += r["country"] is None
        print(json.dumps({k: r[k] for k in KEEP}, ensure_ascii=False))
        n["emitted"] += 1
    broken = len(recs) - sum(map(bool, recs))
    note(f"**{n['emitted']} emitted** of {len(items)} advert(s) in one answer; the site states {total}. Set aside: {n['old']} published before {cut} "
         f"({a.max_age} days; the list gives no deadline), {broken} without a reference or a title, {n['repeats']} repeat(s). Among the emitted: "
         f"{n['undated']} undated, {n['hidden']} whose employer the list does not name, {n['nocountry']} without a Luxembourg canton. {unread} line(s) unread.{stop}")
    if broken or unread or total != len(items):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ADEM JobBoard (Luxembourg): a route refused in writing, read only under the user's own boards.adem.override_robots.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list, in the one stream the page itself loads")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s_.add_argument("--max-age", type=int, default=60, help="days since publication (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
