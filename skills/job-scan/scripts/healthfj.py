#!/usr/bin/env python3
"""Fiji, Ministry of Health & Medical Services — the vacancies of `www.health.gov.fj/vacancy/` (#2790).

  healthfj.py list [--all] [--limit N]

THE ROUTE: the page is a plugin board (`moh-vacancy-manager`) that loads its list on the client from
its own `data-endpoint`, `https://www.health.gov.fj/wp-json/moh-vacancies/v1/listings`. Its script
requires `{"server_time": <epoch>, "jobs": [...]}`. Measured 2026-12-23 12:57:09Z: 53 jobs, 20 open and
33 closed, by the page's own rule: closed when `manual_closed` is "1" or `closes_ts` has passed at
`server_time`; upcoming when `opens_ts` is later; else ongoing, or open.

WHAT IS EMITTED: the jobs the page shows as current (open, ongoing) by default; `--all` adds the
closed archive the page also offers, and the upcoming. Each record:
- the reference (`MOHMS 156/2026`), title, category, place, salary band, number of posts;
- opens and closes in Fiji time as given, the state computed by the page's rule;
- how to apply (`portal`, or `email`) and the portal's address;
- the address: the advert's PDF when the ministry links one (on this host, never opened), else the board, with
  the reference as fragment: one PDF often carries several jobs (live, 2026-12-23);
- the description's LENGTH only.
**The `emails` field and the `contact` person are never copied**: the record says so
(`withheld_fields`, `contacts_withheld`).

THE RULES: `User-agent: *` / `Allow: /` / `Crawl-delay: 3` (12:56:07Z); `Pace` reads the delay. THE
TERMS (`/terms/`, 12:56:32Z): lawful use, no disruption; nothing on automated access (`no-clause`).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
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
from _withheld import withheld_a_contact

HOST = "www.health.gov.fj"
ROUTE = f"https://{HOST}/wp-json/moh-vacancies/v1/listings"
PAGE = f"https://{HOST}/vacancy/"
CURRENT = ("open", "soon", "ongoing")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every current row of the
# run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "reference", "closes", "state"), "sweep": ("list",)}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[healthfj] {msg}", file=sys.stderr)


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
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
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))).strip()
    return s or None


def ts(v):
    s = str(v if v is not None else "").strip()
    return int(s) if re.fullmatch(r"\d{1,12}", s) else None


def state(j, now):
    """The page's own rule (its script, 2026-12-23), in its order. One departure: a job with no closing time is
    `open` here, where the script's arithmetic on an empty string would call it `soon`."""
    closes = ts(j.get("closes_ts"))
    if str(j.get("manual_closed")) == "1" or (closes and closes <= now):
        return "closed"
    if (ts(j.get("opens_ts")) or 0) > now:
        return "upcoming"
    if str(j.get("ongoing")) == "1":
        return "ongoing"
    return "soon" if closes is not None and closes - now <= 604800 else "open"


def on_host(u):
    p = urllib.parse.urlsplit(str(u or ""))
    return u if p.scheme == "https" and p.netloc == HOST else None


def withheld_from(j):
    return ([n for n, k in (("contact:e-mail", "emails"), ("contact:contact_details", "contact")) if clean(j.get(k))])


def record(j, now):
    """The record of one job, or None when it lacks its id or title."""
    ident, title = str(j.get("id") or "").strip(), clean(j.get("title"))
    if not (re.fullmatch(r"\d{1,9}", ident) and title):
        return None
    ref = clean(j.get("reference"))
    advert = on_host(j.get("advert_url"))
    withheld = withheld_from(j)
    r = {
        "source": "healthfj", "ledger_id": f"healthfj:{ident}", "id": ident,
        "url": f"{advert or PAGE}#{urllib.parse.quote(ref or ident)}", "advert_pdf": bool(advert),
        "title": title, "reference": ref, "employer": "Ministry of Health & Medical Services (Fiji)",
        "category": clean(j.get("category")), "place": clean(j.get("location")), "country": "FJ",
        "salary": clean(j.get("salary")), "positions": clean(j.get("positions")),
        "opens": clean(j.get("opens")), "closes": clean(j.get("closes")) or "open until filled",
        "state": state(j, now), "method": clean(j.get("method")),
        "apply_at": clean(j.get("application_url")),
        "description_chars": len(clean(j.get("description")) or ""),
        "withheld_fields": withheld,
    }
    r["contacts_withheld"] = withheld_a_contact(withheld)
    return r


def cmd_list(a, get=fetch):
    code, body = get(ROUTE)
    if code != 200:
        die(f"{ROUTE}: HTTP {code}")
    try:
        d = json.loads(body)
    except ValueError:
        die(f"{ROUTE}: HTTP 200 and not JSON — the route changed.")
    if not (isinstance(d, dict) and isinstance(d.get("jobs"), list) and isinstance(d.get("server_time"), int)):
        die(f"{ROUTE}: HTTP 200 without the `jobs` list and the `server_time` the page's own script requires.")
    now = d["server_time"]
    rows, seen, broken = [], set(), 0
    for j in d["jobs"]:
        r = record(j, now) if isinstance(j, dict) else None
        if r is None:
            broken += 1
        elif r["id"] not in seen:
            seen.add(r["id"])
            rows.append(r)
    shown = rows if a.all else [r for r in rows if r["state"] in CURRENT]
    for r in shown[:a.limit] if a.limit else shown:
        print(json.dumps(r, ensure_ascii=False))
    by = {}
    for r in rows:
        by[r["state"]] = by.get(r["state"], 0) + 1
    note(f"{len(rows)} job(s) read from the route, " + ", ".join(f"{v} {k}" for k, v in sorted(by.items()))
         + f"; {len(shown)} emitted" + ("" if a.all else " (current only; --all adds the closed and the upcoming)")
         + (f", {a.limit} printed under --limit" if a.limit else "") + ".")
    if broken:
        note(f"{broken} job(s) did not read (no id or title).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Fiji, Ministry of Health & Medical Services: vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the current vacancies (--all: and the closed archive)")
    s_.add_argument("--all", action="store_true")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
