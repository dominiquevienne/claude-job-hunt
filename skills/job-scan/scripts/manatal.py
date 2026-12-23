#!/usr/bin/env python3
"""Manatal career pages (`www.careers-page.com/<client>`) — an ATS's hosted lists, per client.

  manatal.py list --client SLUG [--pages N] [--limit N]

THE ROUTE (#2785): the career page is client-side (Vue and axios), and its inline script calls
`GET /api/v1.0/c/<client>/jobs/?page_size=50&page=N&ordering=-is_pinned_in_career_page,-last_published_at`.
The answer is Django REST pagination, `{"count", "next", "previous", "results"}`. Measured
2026-12-23: `cohep` (Honduras) stated 1 785 with `next` set, and returned **20 a page although
50 were asked**; `bedb` (Brunei) stated 0. The walk follows the page number while `next` is set,
and holds the distinct ads against `count`.

THE RULES: `www.careers-page.com/robots.txt` answers 404, so there are no rules, certain
(2026-12-23). THE TERMS: Manatal's Terms and Conditions (www.manatal.com, read 2026-12-23) make
«programs that send them automatic enquiries or requests» a use that needs Manatal's consent.
That is the vendor's clause; under Q63 it is cited on the card and does not switch the adapter
off. Each employer's own terms are read on its own domain.

THE RECORD: address `/<client>/job/<hash>` (never opened), title, the place when the client
fills it, and the description's LENGTH only: its text is never written.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.careers-page.com"
BASE = f"https://{HOST}"
ORDER = "-is_pinned_in_career_page,-last_published_at"
MAX_PAGES = 120
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")
HASH = re.compile(r"[A-Z0-9]{6,12}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-23 (`cohep`, whose rows carry no place).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[manatal] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(client, n):
    return (f"{BASE}/api/v1.0/c/{client}/jobs/?"
            + urllib.parse.urlencode({"page_size": 50, "page": n, "ordering": ORDER}))


def is_list_page(url):
    """True only for a page of one client's `jobs/` route, as `page_url` writes it."""
    p = urllib.parse.urlsplit(url)
    m = re.fullmatch(r"/api/v1\.0/c/([a-z0-9-]+)/jobs/", p.path)
    if (p.scheme, p.netloc, p.fragment) != ("https", HOST, "") or not m or not SLUG.fullmatch(m.group(1)):
        return False
    q = urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    if [k for k, _ in q] != ["page_size", "page", "ordering"]:
        return False
    d = dict(q)
    return d["page_size"] == "50" and d["ordering"] == ORDER and bool(re.fullmatch(r"[1-9]\d{0,3}", d["page"]))


def fetch(url):
    if not is_list_page(url):
        die(f"{url}: not a page of a client's jobs route — this adapter asks for nothing else", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def clean(v):
    v = re.sub(r"\s+", " ", str(v or "")).strip()
    return v or None


def record(client, row):
    """The record of one result, or None when it lacks its id, its hash or its title."""
    ident, h, title = str(row.get("id") or ""), str(row.get("hash") or ""), clean(row.get("position_name"))
    if not (re.fullmatch(r"\d{1,12}", ident) and HASH.fullmatch(h) and title):
        return None
    where = clean(row.get("location_display")) or ", ".join(
        x for x in (clean(row.get("city")), clean(row.get("state")), clean(row.get("country"))) if x) or None
    return {
        "source": "manatal", "client": client, "ledger_id": f"manatal:{client}:{ident}", "id": ident,
        "url": f"{BASE}/{client}/job/{h}", "title": title, "place": where,
        "country": clean(row.get("country")),
        "description_chars": len(re.sub(r"<[^>]+>", "", str(row.get("description") or ""))),
    }


def cmd_list(a, get=fetch):
    client = (a.client or "").strip()
    if not SLUG.fullmatch(client):
        die(f"--client {client!r}: not a client slug (lower-case letters, digits, hyphens).", EXIT_REFUSED)
    out, seen, broken, total, n, ended = [], set(), 0, None, 0, False
    for n in range(1, a.pages + 1):
        url = page_url(client, n)
        code, body = get(url)
        if code == 404 and n == 1:
            die(f"{url}: HTTP 404 — no Manatal client {client!r}.", EXIT_BROKEN)
        if code != 200:
            die(f"{url}: HTTP {code}")
        try:
            d = json.loads(body)
        except ValueError:
            die(f"{url}: HTTP 200 and not JSON — the route changed.")
        if not (isinstance(d, dict) and isinstance(d.get("count"), int) and isinstance(d.get("results"), list)
                and "next" in d):
            die(f"{url}: HTTP 200 and not the paginated list (count, next, results) — the route changed.")
        if n == 1:
            total = d["count"]
        for row in d["results"]:
            r = record(client, row) if isinstance(row, dict) else None
            if r is None:
                broken += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
        if not d["next"]:
            ended = True
            break
        if not d["results"]:
            die(f"{url}: an empty page with `next` set — the pager changed.")
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{client}: {len(out)} job(s) read on {n} page(s); the client states {total}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} result(s) did not read (no id, hash or title).")
        sys.exit(EXIT_PARTIAL)
    if not ended:
        note(f"stopped at the --pages bound ({a.pages}) with `next` still set: partial by design, said.")
        return
    if len(out) < total:
        note(f"{len(out)} read of the {total} the client states: {total - len(out)} missing.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Manatal career pages: one client's open jobs.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="one client's jobs, against the count it states")
    s_.add_argument("--client", required=True, help="the slug in www.careers-page.com/<client>")
    s_.add_argument("--pages", type=int, default=MAX_PAGES, help=f"page bound (default {MAX_PAGES})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        die("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
