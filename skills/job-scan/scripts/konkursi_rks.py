#!/usr/bin/env python3
"""Konkursi (`konkursi.rks-gov.net`, Kosovo): the civil service's electronic recruitment portal (HRMIS), where
ministries, agencies and municipalities publish their competitions. Issue #2650.

  konkursi_rks.py list [--query "zyrtar"] [--pages 5] [--limit N]

THE ROUTE is the portal's own list call, a public POST with no token (owner, 2026-12-14, Q60):
`POST /api/job/getJobPostings/Al`, a JSON body `{"first", "rows", "items", "sorts"}`. The only filter sent is
the one the page's «Statusi» dropdown sends for «Të hapura» (`Status` = 2, «Open» in the bundle's own enum):
the portal held 6 951 procedures on 2026-12-21, 64 of them open. The answer is
`{"data": {"returnObject": {"data": [...], "count": N}}}`; `count` is the board's own total, so the walk
stops when it has read that many, at the page cap, or at an empty page.

A PROCEDURE gives its title (`translate.al`), the institution that recruits (`forOrganisation`, else
`organisation`), sometimes a place (`workplace`), and one advertisement: its reference number, its opening and
closing days. The address is the portal's own details page, `/advertisement/details?refNumber=<RN…>`. A
procedure whose closing day has passed (Kosovo time) is set aside, whatever its status says. Never read:
registration, login, applications, the files.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.error
import urllib.parse
import urllib.request

import _adverts
import _gated  # #1607: redirects follow only where the rules allow the target
from _adverts import text
from _decode import decode_body, decompress_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "konkursi.rks-gov.net"
SOURCE = "konkursi-rks"
LIST = f"https://{HOST}/api/job/getJobPostings/Al"
DETAIL = f"https://{HOST}/advertisement/details?refNumber="
PAGES = 5
PER = 50
OPEN = 2                        # the bundle's enum: Pending=1, Open=2, Closed=3
REF = re.compile(r"^RN\d{4,12}$")
DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})T")
KOSOVO = datetime.timezone(datetime.timedelta(hours=1))   # Central European time; an hour off in summer moves no day that matters

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=5.0, lang="sq-XK")


def gate(url):
    """The guard before every request: the rules, then this host only."""
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_UNKNOWN)
    if not a["allowed"]:
        READER.die(f"{url}: {a['reason']}", _adverts.EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        READER.die(f"{url}: not {HOST} -- never sent", _adverts.EXIT_REFUSED)
    return a


READER.gate = gate


def body(first, rows=PER):
    """The list call's body: the open procedures, `rows` from `first`."""
    status = {"property": "Status", "type": 4, "operators": [0], "exclude": True, "visible": True, "alias": "",
              "options": [], "multipleValues": False, "innerOperator": None, "name": "status",
              "searchForAny": False, "value": OPEN}
    return {"first": first, "rows": rows, "items": [status], "sorts": []}


def post(url, payload):
    """(HTTP code, text), through the guard and the pace; a transport failure is code 0."""
    gate(url)
    READER.pace.wait()
    req = urllib.request.Request(wire_url(url), data=json.dumps(payload).encode(), method="POST", headers={
        "User-Agent": UA, "Accept-Language": READER.lang, "Accept-Encoding": "gzip",
        "Accept": "application/json", "Content-Type": "application/json"})
    try:
        with _gated.urlopen(req, timeout=240) as r:
            return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError, EOFError) as e:
        READER.note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def page_of(raw):
    """`(procedures, count)` of one answer, or `None` when it is not the list's shape."""
    try:
        ro = json.loads(raw)["data"]["returnObject"]
        data, count = ro["data"], ro["count"]
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(data, list) or not isinstance(count, int) or isinstance(count, bool):
        return None
    return data, count


def name_of(o):
    return text((o or {}).get("al")) if isinstance(o, dict) else ""


def day(s):
    m = DAY.match(s) if isinstance(s, str) else None
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1)).isoformat()
    except ValueError:
        return None


def row(p):
    """One procedure as a row, or `None` when it does not read."""
    if not isinstance(p, dict):
        return None
    ads = [a for a in (p.get("advertisments") or []) if isinstance(a, dict) and REF.match(str(a.get("referenceNumber")))]
    title = name_of(p.get("translate"))
    if not ads or not title:
        return None
    ad = max(ads, key=lambda a: str(a.get("startDate") or ""))
    ref = ad["referenceNumber"]
    employer = name_of(p.get("forOrganisation")) or name_of(p.get("organisation")) or None
    place = text(p.get("workplace")) or None
    return {"source": SOURCE, "country": "XK", "ledger_id": f"{SOURCE}:{ref}", "id": ref, "url": DETAIL + ref,
            "title": title, "employer": employer, "place": place, "posted": day(ad.get("startDate")),
            "closes": day(ad.get("closeDate"))}


def cmd_list(a, send=None, today=None):
    send = send or post
    today = (today or datetime.datetime.now(KOSOVO).date()).isoformat()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    n = dict.fromkeys(("pages", "read", "broken", "repeated", "closed", "asked", "emitted"), 0)
    seen, count, stop = set(), None, "the page cap"
    for p in range(a.pages):
        code, raw = send(LIST, body(p * PER))
        got = page_of(raw) if code == 200 else None
        if got is None:
            if p == 0:
                READER.die(f"{LIST}: HTTP {code}, not the list's answer -- a misreading, not an empty board.")
            n["broken"] += 1
            stop = f"page {p + 1}, HTTP {code}"
            break
        data, count = got
        n["pages"] += 1
        for proc in data:
            n["read"] += 1
            r = row(proc)
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if r["closes"] is not None and r["closes"] < today:
                n["closed"] += 1
                continue
            if not _adverts.wanted(" ".join(filter(None, (r["title"], r["employer"], r["place"]))), a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if not data:
            stop = f"page {p + 1}, empty"
            break
        if n["read"] >= count:
            stop = f"the board's own count, {count}"
            break
    READER.note(f"{n['pages']} page(s) of {PER} read, {n['read']} open procedure(s) of the {count} the board counts; "
                f"stopped at {stop}; set aside: {n['closed']} past their closing day, {n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} that do not read; **{n['emitted']} procedure(s) emitted**.")
    if n["broken"] or (count is not None and n["read"] < count and stop != "the page cap"):
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Konkursi (konkursi.rks-gov.net), Kosovo's civil service competitions "
                                            "that are open.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the open competitions")
    s.add_argument("--query", action="append", default=[],
                   help="emit only procedures whose title, institution or place carries these words; may be repeated")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
