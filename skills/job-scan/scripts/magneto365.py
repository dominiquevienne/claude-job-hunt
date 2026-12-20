#!/usr/bin/env python3
"""Magneto365 (`www.magneto365.com`), one board with an instance per country: the first page of each
instance's job list, read from the search response the page carries. Issue #2601.

  magneto365.py list [--country VE,CO,...]

THE NAME WE SEND: `robots.txt` gives `ClaudeBot` (and `anthropic-ai`, `GPTBot`…) `Allow: /`, while `*` refuses
`/*?`. Owner, Q41 (2026-12-10): the more permissive of our two names, and the request goes out UNDER it. So
every request carries `ClaudeBot`, and every URL is guarded for `claudebot`.

THE TERMS: they forbid «spiders», «site copiers» and any «programa, algoritmo o método para acceder, adquirir,
copiar o monitorear», and the rules allow the AI crawlers by name. Owner, Q52 (2026-12-11): the more permissive
text applies, so the board is read. The terms also forbid extracting PERSONAL data, so the record carries none:
no description, no recruiter, nothing beyond the advert's own fields.

THE ROUTE: `/` writes each instance's list (`/<cc>/trabajos/buscar`), or for Colombia a landing (`/co`) that
writes its own. No address is composed. The list page is server-rendered (Next.js): its cards, and in its
payload a `searchResponse` with `totalHits` (the instance's count), and `rows` (the page's adverts, with
`id`, `title`, `jobSlug`, `companyName`, `confidential`, `cities`, `departments`, `publishDate`,
`expirationDate`, the contract and the salary). The rows are read; the cards' links count them.

THE PAGER: the list writes no address for page 2 (a button the script drives), so a run reads the first page
of each instance and says so: «10 of the 36 stated». `?paginator[page]=N` is never composed.

A row past its `expirationDate` is set aside and counted. A row with no id, title or slug makes the run partial.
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
from _ua import BOT_TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.magneto365.com"
BASE = f"https://{HOST}"
AGENTS = ("claudebot",)              # Q41: the name the rules open everything to, and the one we send
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
LIST_RE = re.compile(r'href="(?:https://www\.magneto365\.com)?/([a-z]{2})/trabajos/buscar"')
LANDING_RE = re.compile(r'href="(?:https://www\.magneto365\.com)?/([a-z]{2})"')
CARD_RE = re.compile(r'<h2[^>]*>\s*<a [^>]*href="https://www\.magneto365\.com/([a-z]{2})/empleos/([^"/?#]+)"')
PUSH_RE = re.compile(r'self\.__next_f\.push\(\[1,("(?:\\.|[^"\\])*")\]\)')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[magneto365] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no Crawl-delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(BOT_TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def lists_of(markup):
    """`/` (or a landing) → {cc: list URL} as written, and the landings written for instances with no list."""
    lists = {cc: f"{BASE}/{cc}/trabajos/buscar" for cc in LIST_RE.findall(markup or "")}
    landings = {cc: f"{BASE}/{cc}" for cc in LANDING_RE.findall(markup or "") if cc not in lists}
    return lists, landings


def search_response(markup):
    """The page's payload → its `searchResponse` dict, or None when the page carries none."""
    for m in PUSH_RE.finditer(markup or ""):
        try:
            chunk = json.loads(m.group(1))
        except ValueError:
            continue
        j = re.search(r'"searchResponse"\s*:\s*', chunk)
        if not j:
            continue
        try:
            obj, _end = json.JSONDecoder().raw_decode(chunk, j.end())
        except ValueError:
            return None
        return obj if isinstance(obj, dict) else None
    return None


def day(stamp):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", stamp or "")
    return m.group(1) if m else None


def salary_of(row):
    if row.get("toAgree"):
        return "a convenir"
    lo, hi, unit = row.get("minSalary") or 0, row.get("maxSalary") or 0, row.get("currencyCode") or ""
    if not lo and not hi:
        return None
    return f"{lo}–{hi} {unit}".strip() if hi and hi != lo else f"{lo or hi} {unit}".strip()


def record(cc, row):
    """A row → the record, or None when it cannot be named. Only the advert's own fields; no person."""
    rid, title, slug = row.get("id"), (row.get("title") or "").strip(), row.get("jobSlug")
    if not rid or not title or not slug:
        return None
    confidential = bool(row.get("confidential"))
    return {
        "source": "magneto365", "country": cc.upper(),
        "ledger_id": f"magneto365:{rid}", "id": str(rid),
        "title": title, "employer": None if confidential else (row.get("companyName") or None),
        "employer_confidential": confidential,
        "place": ", ".join(row.get("cities") or []) or None, "region": ", ".join(d for d in row.get("departments") or [] if d) or None,
        "remote": bool(row.get("isRemote")),
        "contract": (row.get("contractOrder") or {}).get("name"),
        "salary": salary_of(row),
        "posted": day(row.get("publishDate")), "closes": day(row.get("expirationDate")),
        "url": f"{BASE}/{cc}/empleos/{slug}",
    }


def cmd_list(a):
    today = datetime.date.today().isoformat()
    code, root = request(BASE + "/")
    if code != 200:
        die(f"{BASE}/: HTTP {code}", EXIT_PARTIAL)
    lists, landings = lists_of(root)
    if not lists and not landings:
        die(f"{BASE}/: 200 but no instance's list is written — the page changed; not an empty board", EXIT_PARTIAL)
    asked = [c.strip().lower() for c in a.country.split(",")] if a.country else sorted(set(lists) | set(landings))
    rows_out, partial, lines = [], 0, []
    for cc in asked:
        url = lists.get(cc)
        if not url and cc in landings:
            code, page = request(landings[cc])
            if code != 200:
                die(f"{landings[cc]}: HTTP {code}", EXIT_PARTIAL)
            url = lists_of(page)[0].get(cc)
        if not url:
            lines.append(f"{cc.upper()}: no list written for this instance — not read")
            partial += 1
            continue
        code, page = request(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        sr = search_response(page)
        if sr is None:
            die(f"{url}: 200 but the page carries no search response — the page changed", EXIT_PARTIAL)
        rows = sr.get("rows") or []
        cards = {slug for c, slug in CARD_RE.findall(page) if c == cc}
        kept = closed = bad = 0
        for row in rows:
            r = record(cc, row)
            if r is None:
                bad += 1
                continue
            if r["closes"] and r["closes"] < today:
                closed += 1
                continue
            rows_out.append(r)
            kept += 1
        partial += bad
        lines.append(f"{cc.upper()}: {kept} emitted of the {len(rows)} on the first page ({len(cards)} cards shown), "
                     f"of the {sr.get('totalHits')} stated; {closed} past their expiry date, {bad} that do not read")
    for r in rows_out:
        print(json.dumps(r, ensure_ascii=False))
    for line in lines:
        note(line)
    note("the first page of each instance only: the list writes no address for the next one, and none is composed.")
    note("no personal data is read or emitted (the terms forbid it): no description, no recruiter; a confidential employer is null.")
    if partial:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Magneto365 — the first page of each instance's job list, under ClaudeBot (Q41). Issue #2601.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="`/`, then each instance's list it writes (1 request each)")
    s.add_argument("--country", help="instances, comma-separated (default: every one `/` writes)")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
