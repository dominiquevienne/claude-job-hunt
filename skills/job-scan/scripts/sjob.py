#!/usr/bin/env python3
"""SJOB (`www.sjob.gl`, Greenland): the job portal of Sermitsiaq/AG — its list is on a host that REFUSES
EVERYONE IN WRITING, so it is read only under the user's own `boards.sjob.override_robots: true`.

  sjob.py list [--limit N] [--max-age 60]

THE RULES (#1951, read 2026-12-10): `www.sjob.gl` refuses nothing. `api.sjob.gl`, from which the page
loads its list, writes `User-agent: *` / `Disallow: /`, and a browser tab would call that same address.
Without the key this adapter requests nothing and exits 7, naming the rule and the key to write. With
it, `_robots.allowed()` prints what is crossed, and `checked_run.py disclaimers` carries it into the
scan report.

**NEVER RUN AGAINST THE REFUSED HOST.** No session of this project has called it (pilot, 2026-12-10).
The address and the shape are read in what the portal publishes and allows: the settings its front
page gives the «tagboard», and the code that uses them (`baseview_dependencie_modules.js`,
`Tagboard.getUrl` and `LabradorApi.transformArticle`, 2026-12-10 08:02:20Z). The first real run
checks the answer against that shape, and stops and says so if it differs.

THE ROUTE — the front page, for the settings; ONE request to the API, built as the page builds it
(the address, the tag groups, `limit` 200, `site_id`); then each advert's own page on `www.sjob.gl`,
which is open. The answer is `{"totalCount": N, "result": [{id, title, published_url, siteDomain,
tags, …}]}`.

THE RECORD — title, tags and address from the list; employer, position and deadline from the «FAKTA»
box of the advert page («Virksomhed», «Stillingstype», «Ansøgningsfrist»), whose form was read on one
advert, 2026-12-10 08:00:33Z. `region` is the municipality among the tags, and `country` is `GL` where
there is one. An advert past its deadline is counted, never emitted; without one, `--max-age` (60 days).

**The box names a contact person with an e-mail («Kontakt»): never emitted, declared.** The advert's
text is not emitted. First refusal or challenge: the run stops. 3 s between requests.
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

BOARD = "sjob"
HOST, API = "www.sjob.gl", "api.sjob.gl"
BASE = f"https://{HOST}"
LIST = f"https://{API}/api/v1/article/"
ADVERT = re.compile(r"/[a-z0-9-]+/[a-z0-9-]+/\d+")
BOARD_JS = re.compile(r"dachserData\.push\('tagboard', \{(.*?)\n\s*\}\);", re.S)
GROUPS = re.compile(r"groups:\s*(\[\[.*?\]\])", re.S)
FACTS = re.compile(r'<div id="factbox-content-\d+"[^>]*>(.*?)</div>', re.S)
REGIONS = ("avannaata", "qeqertalik", "qeqqata", "sermersooq", "kujalleq")
MONTHS = {m: i for i, m in enumerate("januar februar marts april maj juni juli august september oktober november december".split(), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "position", "region", "categories", "posted",
        "closes", "withheld_fields", "contacts_withheld")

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
        die(f"{url}: refused in writing — {parts.netloc} writes `Disallow: {a.get('rule')}` for every client, and the list of this "
            f"board is on it. **This adapter requested nothing.** The one exit is yours to take, in your own name: "
            f"`boards.{BOARD}.override_robots: true` in config.yml. See shared/setup.md 5h and shared/robots-policy.md; the address "
            f"that would get blocked is yours.", EXIT_REFUSED)
    if not (url.startswith(LIST) or (parts.netloc == HOST and not parts.query and (parts.path == "/" or ADVERT.fullmatch(parts.path)))):
        die(f"{url}: neither the front page, its list nor an advert — never sent", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    """`(code, text)`; code 0 when the transport itself failed."""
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


def text(v):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", v))).strip() or None if isinstance(v, str) else None


def list_url(page):
    """The list's address, built from the front page's settings as `Tagboard.getUrl` builds it; None when a setting is missing."""
    m = BOARD_JS.search(page or "")
    if not m:
        return None
    cfg = m.group(1)
    g = {k: (re.search(rf"\b{k}: '([^']*)'", cfg) or [None, None])[1] for k in ("url", "articleFetchCount", "siteId")}
    groups = GROUPS.search(cfg)
    try:
        groups = json.loads(groups.group(1)) if groups else None
    except ValueError:
        groups = None
    if not (g["url"] or "").startswith(LIST) or not (g["articleFetchCount"] or "").isdigit() or not groups:
        return None
    tag = lambda t: "tag:" + (f'"{t.strip()}"' if " " in t.strip() else t.strip())
    clause = " AND " + " AND ".join("(" + " OR ".join(tag(t) for t in group) + ")" for group in groups)
    # JavaScript's encodeURIComponent leaves these characters alone
    return (g["url"] + urllib.parse.quote(clause, safe="!'()*-._~") + f"&fields=*,-bodytext,-ai_*,-bodytextHTML&limit={g['articleFetchCount']}"
            + (f"&site_id={g['siteId']}" if g["siteId"] else ""))


def danish_day(s):
    m = re.search(r"\b(\d{1,2})\.?\s+([a-z]+)\s+(\d{4})\b", (s or "").lower())
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))) if m and m.group(2) in MONTHS else None
    except ValueError:
        return None


def facts(page):
    """The «FAKTA» box as `{label: value}`, or None when the page has none. A line without a label is kept under None: never emitted."""
    m = FACTS.search(page or "")
    if not m:
        return None
    out = {}
    for p in re.findall(r"<p[^>]*>(.*?)</p>", m.group(1), re.S):
        line = text(p) or ""
        label, colon, value = line.partition(":")
        out[label.strip().lower() if colon else None] = value.strip() if colon else line
    return out


def record(x, page):
    path = x["published_url"]
    got, tags = facts(page), [t.strip() for t in (x.get("tags") or "").split(",") if t.strip()]
    region = next((t for t in tags if t.lower() in REGIONS), None)
    posted = re.search(r'<meta property="article:published_time" content="(\d{4}-\d\d-\d\d)', page or "")
    closes = danish_day((got or {}).get("ansøgningsfrist"))
    rec = {"source": BOARD, "country": "GL" if region else None, "ledger_id": f"{BOARD}:{x['id']}", "id": str(x["id"]), "url": BASE + path,
           "title": text(x.get("title")), "employer": (got or {}).get("virksomhed") or None, "position": (got or {}).get("stillingstype") or None,
           "region": region, "categories": [t for t in tags if t != region] or None, "posted": posted.group(1) if posted else None,
           "closes": closes.isoformat() if closes else None}
    if got and (got.get("kontakt") or got.get(None)):
        rec["withheld_fields"], rec["contacts_withheld"] = ["contact:name", "contact:e-mail"], True
    return rec, got is not None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    gate(LIST)   # before any request: without the key, nothing at all is sent
    code, page = get(BASE + "/")
    url = list_url(page) if code == 200 else None
    if not url:
        die(f"{BASE}/: HTTP {code}, the tagboard's settings were not read — the page changed; the list was not asked.", EXIT_PARTIAL)
    code, body = get(url)
    if code in (401, 403, 429):
        die(f"{LIST}: HTTP {code} — the host answers the run directly. Stopped: no retry, no other route.", EXIT_REFUSED)
    try:
        j = json.loads(body) if code == 200 else None
    except ValueError:
        j = None
    rows = j.get("result") if isinstance(j, dict) else None
    total = j.get("totalCount") if isinstance(j, dict) else None
    good = [x for x in rows if isinstance(x, dict) and x.get("id") and text(x.get("title")) and isinstance(x.get("published_url"), str)
            and ADVERT.fullmatch(x["published_url"])] if isinstance(rows, list) else []
    if not isinstance(rows, list) or (rows and not good):
        die(f"{LIST}: HTTP {code}, {len(body)} characters, {len(rows) if isinstance(rows, list) else 'no'} result(s), {len(good)} with an id, a title "
            f"and an address — **not the shape the page's own code reads**. This route had never been run by this project: report it with "
            f"`board-request`; a misreading, not an empty board.", EXIT_PARTIAL)
    n = dict.fromkeys(("emitted", "closed", "old", "undated", "nobox", "noregion", "repeats"), 0)
    seen, unread, stop = set(), [], ""
    for x in good:
        if x["id"] in seen:
            n["repeats"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            stop = f" Stopped by --limit {a.limit}."
            break
        seen.add(x["id"])
        code, page = get(BASE + x["published_url"])
        if code != 200:
            unread.append(x["published_url"])
            if code in (401, 403, 429):
                stop = f" Stopped: {HOST} answered HTTP {code}, the rest was not asked."
                break
            continue
        rec, box = record(x, page)
        if rec["closes"] and rec["closes"] < today.isoformat():
            n["closed"] += 1
            continue
        if not rec["closes"] and rec["posted"] and rec["posted"] < cut:
            n["old"] += 1
            continue
        n["undated"] += not rec["closes"]
        n["nobox"] += not box
        n["noregion"] += not rec["region"]
        print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
        n["emitted"] += 1
    stated = total if isinstance(total, int) else None
    note(f"**{n['emitted']} emitted** of {len(rows)} advert(s) listed; the API states {stated if stated is not None else 'no total'}"
         + (f", {stated - len(rows)} more than it listed" if stated is not None and stated > len(rows) else "")
         + f". Set aside: {n['closed']} closed by their own deadline, {n['old']} without a deadline and published before {cut} ({a.max_age} days), "
         f"{len(rows) - len(good)} without an id, a title or an address, {n['repeats']} repeat(s). Among the emitted: {n['undated']} without a readable "
         f"deadline, {n['nobox']} whose page has no «FAKTA» box, {n['noregion']} without a Greenlandic municipality. {len(unread)} advert page(s) "
         f"unread{': ' + ', '.join(unread[:5]) if unread else ''}.{stop}")
    if unread or len(rows) != len(good) or (stated is not None and stated > len(rows)):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="SJOB (Greenland): a list refused in writing, read only under the user's own boards.sjob.override_robots.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the portal's list, then each advert's page")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s_.add_argument("--max-age", type=int, default=60, help="days since publication, for an advert without a deadline (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
