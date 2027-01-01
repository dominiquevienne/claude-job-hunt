#!/usr/bin/env python3
"""SimplyHired (United States, Indeed) — the first pages of its «Remote Jobs in United States» search, under Claude-User (#2909).

  simplyhired.py list [--pages N] [--limit N] [--from FILE]

THE NAME WE SEND AND THE TERMS: `robots.txt` refuses everything to a group that names `ClaudeBot`, `anthropic-ai`,
GPTBot, CCBot and others. It does not name `Claude-User`, which falls under `*`: that group refuses `/a/job-details/`,
`/job-id/`, `/serp…`, `/c/jobs-api/`, `/out?r=` and more, but not `/search?…` or `/job/…`. The terms are Indeed's
(`/about/terms-of-service` redirects to `https://www.indeed.com/legal#tos`). They forbid any automated system, «AI or
Agentic AI» included, without Indeed's written permission, «(we conditionally grant permission to crawl the Site solely
as outlined in our robots.txt file)». The owner ruled on 2027-01-01 (Q108 «a», under Q52 «le plus permissif»): the
board is ON by default, under Claude-User, and every path `*` refuses stays refused. Every request carries Claude-User
(Q41) and every URL is guarded for `claude-user`. **If the rules stop answering `claude-user` on the list, nothing is
sent.** Nothing this adapter emits is used to train a model (the clause's second sentence).

THE ROUTE: `/search?q=remote&l=united+states`, the address the home page links («Remote Jobs - United States»), never
rebuilt. It is a Next.js page: `__NEXT_DATA__` → `props.pageProps` holds `jobs` (20 a page), `resultCount` (the stated
total) and `currentPageNumber`. Paging is by an opaque cursor: the next page is the `href` of the pager's own «Next
page» link (`data-testid="pageNumberBlockNext"`), followed as written and never composed. Pages are deduplicated by
`jobKey`. A run reads the first `--pages` (default 5) and sets what it read against the stated total: a declared sample
of one search, never the board.

Measured 2027-01-01 15:53:36Z (458 323 B, HTTP 200 under Claude-User; the same client had a Cloudflare 403 on
2026-12-25): 20 jobs, `resultCount` 105 877; the pilot's tab of 2026-12-31 read «Top 98726 Remote Jobs in United
States». No adapter run was made against the host.

THE RECORD (the list only — no job page is opened): `jobKey` (the ledger key), the address `/job/<jobKey>` (the page's
own `botUrl`; the click and apply links go through `/out?r=`, which `*` refuses, and are never kept), title, company,
place, the salary as shown, job types, remote attributes, the date the job reached Indeed (`dateOnIndeed`, epoch ms →
UTC date), `sponsored`. No summary is carried. An e-mail address or a telephone number in a title is withheld and
declared. `country` is US: the search is «united states».

PARTIAL (exit 6): a job whose `botUrl` is not `/job/<its jobKey>`, or with no title. A page with no `__NEXT_DATA__` or
no `jobs` list is a misreading, not an empty board; a Cloudflare refusal is said as such, and the route is then the
user's own browser (Q40): save the list page from it and pass it with `--from`.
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

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
# **SCOPE: the first pages of one search («remote», «united states») — a declared sample.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

HOST = "www.simplyhired.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/search?q=remote&l=united+states"
AGENTS = ("claude-user",)            # Q41/Q108: the name the rules leave the list open to, and the one we send
SOURCE_NAME = "SimplyHired"
_PACE = Pace(HOST, own=2.0)

NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>', re.S)
NEXT_LINK = re.compile(r'<a\b[^>]*\bdata-testid="pageNumberBlockNext"[^>]*>')
HREF = re.compile(r'\bhref="([^"]*)"')
JOB_KEY = re.compile(r"[A-Za-z0-9_-]{16,200}")
CURSOR_PAGE = re.compile(re.escape(LIST) + r"&cursor=[A-Za-z0-9%_.~-]{1,2000}")

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[simplyhired] {msg}", file=sys.stderr)


def is_list(url):
    """The search the home page links, or one of its pages reached by the pager's own cursor."""
    return url == LIST or CURSOR_PAGE.fullmatch(url or "") is not None


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']} — Indeed's terms grant crawling only as its robots.txt outlines (Q108): never sent",
            EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the «remote, united states» search — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": ua_for(TOKEN), "Accept": "text/html", "Accept-Language": "en-US,en;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        try:
            body = decode_body(e.read(), e.headers)[0]
        except (OSError, ValueError):
            body = ""
        return e.code, body
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def challenged(code, body):
    """A Cloudflare refusal served to our client: a 403 or 503 whose page is a challenge."""
    return code in (403, 503) and ("Just a moment" in (body or "") or "cf-chl" in (body or ""))


def page_props(body):
    """`props.pageProps` of the page's `__NEXT_DATA__`, or None when there is none or it has no `jobs` list."""
    m = NEXT_DATA.search(body or "")
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
    except ValueError:
        return None
    pp = ((d.get("props") or {}).get("pageProps") if isinstance(d, dict) else None)
    return pp if isinstance(pp, dict) and isinstance(pp.get("jobs"), list) else None


def next_page(body):
    """The absolute address of the pager's own «Next page» link, or None. Followed as written, never composed."""
    m = NEXT_LINK.search(body or "")
    h = HREF.search(m.group(0)) if m else None
    if not h:
        return None
    return urllib.parse.urljoin(BASE + "/", htmlmod.unescape(h.group(1)))


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def day(ms):
    """`dateOnIndeed` (epoch milliseconds) → its UTC date, or None."""
    if isinstance(ms, bool) or not isinstance(ms, (int, float)) or ms <= 0:
        return None
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).date().isoformat()
    except (OverflowError, OSError, ValueError):
        return None


def listed(v):
    if not isinstance(v, list):
        return None
    return ", ".join(str(x) for x in v if x) or None


def record(j):
    """One job of `pageProps.jobs` → a record, or None when its address is not `/job/<its jobKey>` or it has no title."""
    key = j.get("jobKey")
    title = scrub(j.get("title"))
    if not (isinstance(key, str) and JOB_KEY.fullmatch(key) and j.get("botUrl") == f"/job/{key}" and title):
        return None
    return declare({
        "source": "simplyhired",
        "country": "US",
        "ledger_id": f"simplyhired:{key}", "id": key,
        "url": f"{BASE}/job/{key}",
        "title": title,
        "employer": scrub(j.get("company")) or None,
        "location": scrub(j.get("location")) or None,
        "salary_as_shown": scrub(j.get("salaryInfo")) or None,
        "contract": listed(j.get("jobTypes")),
        "workplace": listed(j.get("remoteAttributes")),
        "posted": day(j.get("dateOnIndeed")),
        "sponsored": bool(j.get("sponsored")),
        "published_by": SOURCE_NAME,
    })


def read_saved(path):
    try:
        with open(path, "rb") as f:
            return decode_body(f.read())[0]
    except OSError as e:
        die(f"{path}: {type(e).__name__}: {e}")


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1.", EXIT_REFUSED)
    out, seen, unread, said, why, n = [], set(), 0, None, None, 0
    url = LIST
    while True:
        n += 1
        if a.source and n == 1:
            code, body = 200, read_saved(a.source)
        else:
            code, body = get(url)
        if challenged(code, body):
            die(f"{url}: HTTP {code}, a Cloudflare challenge served to our client — the route is then the user's own browser "
                f"(Q40): save this page from it and pass it with --from.")
        if code != 200:
            die(f"{url}: HTTP {code}")
        pp = page_props(body)
        if pp is None:
            die(f"{url}: HTTP 200, no `__NEXT_DATA__` jobs list in {len(body or '')} characters — a misreading, "
                "not an empty board.", EXIT_PARTIAL)
        if said is None and isinstance(pp.get("resultCount"), int):
            said = pp["resultCount"]
        fresh = 0
        for j in pp["jobs"]:
            r = record(j) if isinstance(j, dict) else None
            if r is None:
                unread += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            out.append(r)
            fresh += 1
        if not pp["jobs"]:
            why = "the end of the list"
            break
        if n >= a.pages or a.source:
            why = "--from (one saved page)" if a.source else f"--pages {a.pages}"
            break
        nxt = next_page(body)
        if nxt is None:
            why = "the end of the list (no «Next page» link)"
            break
        if not is_list(nxt):
            die(f"{nxt}: the «Next page» link leaves the search — never sent", EXIT_PARTIAL)
        if not fresh:
            why = "a page with no job not already read"
            break
        url = nxt
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} job(s) read on {n} page(s) in the site's order, against "
         f"{said if said is not None else 'an unstated number'} stated for «remote, united states»; stopped at {why}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + " — a declared sample, never the board.")
    if unread:
        note(f"PARTIAL: {unread} job(s) with no address of their own (`/job/<jobKey>`) or no title.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="SimplyHired (US): the first pages of its «remote» search, under Claude-User (Q108).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first pages of the «remote, united states» search, a declared sample")
    s_.add_argument("--pages", type=int, default=5, help="stop after this many pages (default 5)")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--from", dest="source", metavar="FILE",
                    help="read one list page saved from the user's own browser instead of sending anything")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
