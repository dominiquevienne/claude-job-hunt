#!/usr/bin/env python3
"""Haystack (`haystackapp.io`): the country hub pages alone, `/jobs/in/<country>` and `?page=N`, 30 adverts a page.
**No advert page is opened: the hub page carries every advert's fields in the state it serves.**

  haystack.py list [--country SLUG ...] [--max-pages N | --full] [--max-age DAYS]

THE RULES (#914, 2026-12-13): `haystackapp.io/robots.txt` names `Claude-User` and `ClaudeBot` in a group of «AI
assistants and answer engines: explicitly allowed», `Allow: /`, refusing `/admin`, `/auth`, `/app`, `/api/`,
`/redirect/` and an analytics beacon. Nothing this tool asks is refused. The terms of use (read 2026-12-12) allow
material to be viewed «for your personal use only»: one person reading for their own search. No `Crawl-delay` is
written; our own pace is 2 s. **`web.haystackapp.io` and `eu.haystackapp.io`, the hosts of 2026-09-25, answer
CloudFront's «Request blocked» to our client (2026-12-08, again 2026-12-13): they are never asked.**

THE ROUTE: a hub page is a server-rendered page whose serialised state holds `jobs:[…]`, one object per advert of the
page: `id` (a UUID), `title`, `company`, `city`, `state`, `country`, `work_mode`, `job_type`,
`standardized_job_type`, `salary_min`/`salary_max`/`salary_currency`/`salary_period`, `posted_at`, and `source` —
the system Haystack read the advert from (`oracle`, `greenhouse`, `lever`, `ashby`…). A second array, `atsJobs`, is
not this page's list and is never read. The page states «Browse N live jobs in <country>»: printed, never compared.

AN AGGREGATOR: `aggregated_from` carries `source` when it names a system. `feed` and `default` name none: then
`aggregated_from` is null and the run counts them. The advert's own page (`/jobs/<id>`) is where it is read in full.

THE SALARY: `salary` is emitted only when the served state carries a bound. An advert whose page shows «Salary not
listed» carries no figure at all (measured on 2026-12-13, and its `JobPosting` has no `baseSalary`): nothing hidden is
published.

THE DATES: the hub is ordered by the day Haystack LISTED an advert (`activated_at`), not the day it was posted: on
2026-12-13 page 1 of the British hub held adverts posted in May and June. `posted` is the employer's `posted_at`, null
when Haystack has none (21 of 23 on the Swiss hub that day); `listed` is `activated_at`. An advert is judged on
`posted`, else on `listed`; `--full` stops at a page wholly listed before the cut.

NOT EMITTED, EACH COUNTED: an advert posted (else listed) more than `--max-age` days ago; an advert of the hub whose own `country`
is not the hub's; an advert already read on an earlier page of the run.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import kept_zero
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "haystackapp.io"
BASE = f"https://{HOST}"
SAMPLE_PAGES, MAX_AGE = 2, 30

# The hubs `sitemap-hubs.xml` declared on 2026-12-13, slug → (ISO code, the `country` its adverts carry).
COUNTRIES = {
    "united-kingdom": ("GB", "United Kingdom"), "united-states": ("US", "United States"), "canada": ("CA", "Canada"),
    "germany": ("DE", "Germany"), "france": ("FR", "France"), "netherlands": ("NL", "Netherlands"),
    "ireland": ("IE", "Ireland"), "spain": ("ES", "Spain"), "india": ("IN", "India"), "australia": ("AU", "Australia"),
    "austria": ("AT", "Austria"), "belgium": ("BE", "Belgium"), "switzerland": ("CH", "Switzerland"),
    "luxembourg": ("LU", "Luxembourg"), "italy": ("IT", "Italy"), "poland": ("PL", "Poland"),
}
DEFAULT_COUNTRY = "united-kingdom"
UNNAMED_SOURCES = ("feed", "default", "")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "location", "work_mode", "employment_type",
        "salary", "posted", "listed", "aggregated_from")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[haystack] {msg}", file=sys.stderr)


def hub_url(slug, n=1):
    return f"{BASE}/jobs/in/{slug}" + (f"?page={n}" if n > 1 else "")


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    m = re.fullmatch(r"/jobs/in/([a-z-]+)", parts.path)
    if parts.netloc != HOST or not m or m.group(1) not in COUNTRIES or not (
            parts.query == "" or re.fullmatch(r"page=[1-9]\d{0,3}", parts.query)):
        die(f"{url}: not a country hub page of {HOST} — this tool asks for nothing else, never sent")
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def _balanced(s, i):
    """The index just past the bracket that closes the one opened before `i`; strings are skipped whole."""
    depth, quoted = 1, False
    while i < len(s):
        c = s[i]
        if quoted:
            if c == "\\":
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if not depth:
                return i + 1
        i += 1
    return None


_VALUE = r'("(?:[^"\\]|\\.)*"|null|true|false|-?\d+(?:\.\d+)?)'
FIELDS = ("title", "company", "city", "state", "country", "work_mode", "job_type", "standardized_job_type",
          "salary_min", "salary_max", "salary_currency", "salary_period", "posted_at", "activated_at", "source")


def _scalar(raw):
    if raw.startswith('"'):
        try:
            return json.loads(re.sub(r"\\x([0-9a-fA-F]{2})", r"\\u00\1", raw)) or None
        except ValueError:
            return None
    return json.loads(raw)


def adverts(page):
    """The page's `jobs:[…]` as dicts, in order; None when the page carries no such array."""
    m = re.search(r"(?<![A-Za-z_$])jobs:\$R\[\d+\]=\[", page)
    if not m:
        return None
    end = _balanced(page, m.end())
    if end is None:
        return None
    arr, out = page[m.end():end - 1], []
    for o in re.finditer(r'\$R\[\d+\]=\{id:"([0-9a-f-]{36})"', arr):
        close = _balanced(arr, o.end())
        body = arr[o.start():close] if close else ""
        job = {"id": o.group(1)}
        for k in FIELDS:
            v = re.search(rf"[{{,]{k}:{_VALUE}", body)
            job[k] = _scalar(v.group(1)) if v else None
        out.append(job)
    return out


def _posted(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def _iso(d):
    return d.isoformat() if d else None


def _age(j):
    """The date an advert is judged on: posted by the employer, else listed by Haystack."""
    return _posted(j["posted_at"]) or _posted(j["activated_at"])


def record(j, iso):
    salary = None
    if j["salary_min"] is not None or j["salary_max"] is not None:
        salary = {"min": j["salary_min"], "max": j["salary_max"], "currency": j["salary_currency"],
                  "period": j["salary_period"]}
    src = (j["source"] or "").strip()
    return {"source": "haystack", "country": iso, "ledger_id": f"haystack:{j['id']}", "id": j["id"],
            "url": f"{BASE}/jobs/{j['id']}", "title": j["title"], "employer": j["company"],
            "location": ", ".join(x for x in (j["city"], j["state"]) if x) or None, "work_mode": j["work_mode"],
            "employment_type": j["standardized_job_type"] or j["job_type"], "salary": salary,
            "posted": _iso(_posted(j["posted_at"])), "listed": _iso(_posted(j["activated_at"])),
            "aggregated_from": None if src.lower() in UNNAMED_SOURCES else src}


def sweep(slug, a, get, cut, seen, tally):
    iso, name = COUNTRIES[slug]
    n, pages, stop, stated = 1, 0, None, None
    while stop is None:
        url = hub_url(slug, n)
        code, page = get(url)
        jobs = adverts(page) if code == 200 else None
        if not jobs:
            if n == 1:
                die(f"{url}: HTTP {code}, no `jobs` array — the hub did not read; this is not an empty board.",
                    EXIT_PARTIAL)
            note(f"{url}: HTTP {code}, no `jobs` array — not read, named here")
            tally["missed"] += 1
            break
        pages += 1
        if n == 1:
            m = re.search(r"Browse ([\d,]+) live jobs in", page)
            stated = int(m.group(1).replace(",", "")) if m else None
        for j in jobs:
            tally["read"] += 1
            if j["id"] in seen:
                tally["again"] += 1
                continue
            seen.add(j["id"])
            posted = _age(j)
            if not (j["title"] and posted):
                tally["unread"] += 1
            elif j["country"] != name:
                tally["elsewhere"] += 1
            elif posted < cut:
                tally["old"] += 1
            else:
                rec = record(j, iso)
                tally["unnamed"] += rec["aggregated_from"] is None
                tally["undated"] += rec["posted"] is None
                print(json.dumps({k: rec[k] for k in KEEP}, ensure_ascii=False), flush=True)
                tally["emitted"] += 1
        written = re.search(rf'href="/jobs/in/{re.escape(slug)}\?page={n + 1}"', page)
        if all((_posted(j["activated_at"]) or cut) < cut for j in jobs):
            stop = f"page {n} was wholly listed more than {a.max_age} days ago"
        elif not written:
            stop = f"page {n} writes no page {n + 1}"
        elif not a.full and n >= (a.max_pages or SAMPLE_PAGES):
            stop = "SAMPLE"
        else:
            n += 1
    scope = f"{name}: {pages} hub page(s)"
    scope += (" — a SAMPLE (`--full` walks the written pages until one was wholly listed before the cut)"
              if stop == "SAMPLE" else f", stopped because {stop}" if stop else ", stopped on a page that did not read")
    note(scope + (f"; the hub states «Browse {stated:,} live jobs»: printed, never compared." if stated is not None
                  else "; the hub states no count this run."))


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    slugs = a.country or [DEFAULT_COUNTRY]
    for s in slugs:
        if s not in COUNTRIES:
            die(f"--country {s}: not a hub this tool knows ({', '.join(sorted(COUNTRIES))})")
    tally = dict.fromkeys(("read", "emitted", "old", "elsewhere", "again", "unread", "unnamed", "undated", "missed"), 0)
    seen = set()
    for s in dict.fromkeys(slugs):
        sweep(s, a, get, cut, seen, tally)
    t = tally
    note(f"{t['read']} advert(s) read: **emitted {t['emitted']}** · posted (else listed) more than {a.max_age} days ago: {t['old']} · "
         f"another country than the hub's: {t['elsewhere']} · already read this run: {t['again']} · "
         f"adverts that do not read: {t['unread']} · hub pages that did not read: {t['missed']}.")
    note(f"aggregated: {t['emitted'] - t['unnamed']} emitted advert(s) name the system they were read from "
         f"(`aggregated_from`), {t['unnamed']} do not (`feed`/`default`). Haystack relays; apply where its page sends you.")
    if t["undated"]:
        note(f"{t['undated']} emitted advert(s) carry no `posted_at` in Haystack's data: `posted` is null and they were "
             f"judged on `listed`, the day Haystack listed them — the employer's own date is on the advert's page.")
    if not t["emitted"] and t["read"] and not t["missed"] and not t["unread"]:
        note(kept_zero(t["read"]))
    if t["missed"] or t["unread"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Haystack: the country hub pages alone, 30 adverts a page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the hub pages of one or more countries; no advert page is opened")
    s.add_argument("--country", action="append", metavar="SLUG",
                   help=f"a hub slug, repeatable (default {DEFAULT_COUNTRY}); one of: {', '.join(sorted(COUNTRIES))}")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-pages", type=int, help=f"hub pages per country (default {SAMPLE_PAGES})")
    g.add_argument("--full", action="store_true", help="walk the written pages until one was wholly listed before --max-age")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"an advert posted longer ago than this is not emitted (default {MAX_AGE} days)")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
