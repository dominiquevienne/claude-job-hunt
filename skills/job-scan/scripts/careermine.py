#!/usr/bin/env python3
"""CareerMine (`www.careermine.com`, worldwide): a job board for the mining industry, with one page per country.
A country's page, read over HTTP from the data the page itself embeds. Issue #2684.

  careermine.py list --country eritrea [--limit N]

THE RULES (`robots.txt`, 200, 162 B, 2026-12-22): `*` allows `/`, refuses only `/api/gmapi`, and asks for
`Crawl-delay: 10`, which `Pace` applies. The request goes out under Claude-User.

THE TERMS: `/` links no terms, conditions or privacy page in the page it serves (read 2026-12-22): `none-found`.

THE ROUTE: `/jobs/<country>` is a Next.js page. Its `__NEXT_DATA__` holds `props.pageProps.data.jobs`: the
`result_count` the page prints as «<N> Jobs in <Country>», and the jobs themselves (`pages`). Only the country slugs
in COUNTRIES below are requested — each was given by a search result or a page, never composed. A country whose
`result_count` exceeds the jobs its page holds is a partial run (exit 6): no pager is guessed.

THE RECORD: id, title, organisation, the job page, published and expiry dates, the address the job gives, its
occupational fields and remote options. A job past its expiry, or not «published», is counted apart and not emitted.
No job page is requested.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.careermine.com"
BASE = f"https://{HOST}"
# slug → ISO2. A slug enters this table only when a search result or a page has named it.
COUNTRIES = {"eritrea": "ER"}
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
DATA_RE = re.compile(r'(?s)<script id="__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careermine] {msg}", file=sys.stderr)


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    if parts.query or parts.path not in {f"/jobs/{s}" for s in COUNTRIES}:
        die(f"{url}: only the country pages of the table are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # the host's Crawl-delay (10 s) wins over our 2 s
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def when(value):
    try:
        return datetime.datetime.fromisoformat(value) if value else None
    except (TypeError, ValueError):
        return None


def labels(terms):
    return [t["label"] for t in terms or () if isinstance(t, dict) and t.get("label")]


def record(job, iso2):
    """One job of the page's data → the record, or None when it cannot be named."""
    if not isinstance(job, dict):
        return None
    path = ((job.get("url") or {}).get("path") or "") if isinstance(job.get("url"), dict) else ""
    title = re.sub(r"\s+", " ", htmlmod.unescape(job.get("title") or "")).strip()
    if not job.get("id") or not title or not path.startswith("/job/"):
        return None
    pub, exp = when(job.get("published")), when(job.get("expiration"))
    return {
        "source": "careermine", "country": iso2, "ledger_id": f"careermine:{job['id']}", "id": str(job["id"]),
        "title": title, "employer": job.get("organization") or None,
        "published": pub.isoformat() if pub else None, "expires": exp.isoformat() if exp else None,
        "address": job.get("address") or [], "fields": labels(job.get("occupationalField")),
        "remote": labels(job.get("remoteOptions")),
        "state": ((job.get("workflowState") or {}).get("value")) if isinstance(job.get("workflowState"), dict) else None,
        "url": BASE + path,
    }


def jobs_of(page):
    m = DATA_RE.search(page)
    if not m:
        return None
    try:
        j = json.loads(m.group(1))["props"]["pageProps"]["data"]["jobs"]
        return int(j["result_count"]), list(j["pages"] or [])
    except (ValueError, KeyError, TypeError):
        return None


def cmd_list(a):
    if a.country not in COUNTRIES:
        die(f"--country {a.country}: not in the table ({', '.join(sorted(COUNTRIES))}) — never composed", EXIT_REFUSED)
    url, iso2 = f"{BASE}/jobs/{a.country}", COUNTRIES[a.country]
    code, page = request(url)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    got = jobs_of(page)
    if got is None:
        die(f"{url}: no `__NEXT_DATA__` jobs with a result_count — the page has changed", EXIT_PARTIAL)
    total, jobs = got
    t, seen, emitted, expired, unpublished, bad = now(), set(), 0, 0, 0, 0
    for job in jobs:
        r = record(job, iso2)
        if r is None:
            bad += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["state"] != "published":
            unpublished += 1
            continue
        if r["expires"] and datetime.datetime.fromisoformat(r["expires"]) < t:
            expired += 1
            continue
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{a.country}: {emitted} emitted, {expired} past their expiry, {unpublished} not published, {bad} that do not "
         f"read; {len(seen)} distinct; the page states {total}")
    note("the country's page and the data it embeds; no job page is read.")
    if bad or len(seen) != total:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="CareerMine (mining, worldwide) — a country's jobs. Issue #2684.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="one country's page (1 request)")
    s.add_argument("--country", required=True, help=f"one of: {', '.join(sorted(COUNTRIES))}")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
