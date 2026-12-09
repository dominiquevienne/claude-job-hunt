#!/usr/bin/env python3
"""ikman.lk Jobs (`ikman.lk`, Sri Lanka — the country's largest classifieds site, its Jobs
category): the newest job ads, page by page, from the `initialData` the list page ships —
**never the posters' telephone numbers**.

  ikman_jobs.py list [--pages N] [--limit N]

THE RULES: `ikman.lk/robots.txt` (2 279 B, 2026-12-09) names `ClaudeBot`, `anthropic-ai`,
`Claude-SearchBot` and other AI agents and allows them `/` — not `Claude-User`, the token this
project sends, so `*` governs: it refuses query parameters (`sort=`, `filters=`, `query=`,
`type=`, `phones=` …), account/edit/payment paths and `/*--*`. `allowed()` answers
`/en/ads/sri-lanka/jobs` and `?page=N` allowed, certain, under `*`.

THE PAGE: `window.initialData` → `serp.ads.data` — `ads` (25 a page, plus a top ad) and
`paginationData` {total, pageSize, activePage}. An ad: id, slug, title, `details` (the
employer, or «Private Poster»), category {name}, location, `timeStamp` (a relative age as the
site writes it — «6 days», «1 hour», «bump_up»), and `isJobAd.apply_via` whose keys name the
application channels (`dashboard`, `phone_number`, `email` …) and whose values **hold the
poster's mobile numbers**.

THE RECORD — an allow-list: id, url (`/en/ad/<slug>`), title and employer (scrubbed of
telephones and e-mail addresses), category, location, `age` (the relative age as written) and
`apply_channels` — the channels' NAMES only. Never a telephone number, never a description.

THE WITNESS: `total` printed beside the pages read — never this run's denominator.

Measured for #1885, 2026-12-09.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "ikman.lk"
LIST = "https://ikman.lk/en/ads/sri-lanka/jobs"
AD = "https://ikman.lk/en/ad/{}"
RETRY_WAIT = 10
sleep = time.sleep
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()./\-]{6,}\d", seven=False)
CHANNELS = {"dashboard": "dashboard", "phone_number": "phone", "phone_numbers": "phone", "email": "email", "url": "external"}

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "location"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ikman] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def data_of(body):
    """`serp.ads.data` of the page's `window.initialData`, or None."""
    i = (body or "").find("window.initialData")
    if i < 0:
        return None
    j = body.find("{", i)
    try:
        d, _ = json.JSONDecoder().raw_decode(body[j:])
        data = d["serp"]["ads"]["data"]
    except (ValueError, KeyError, TypeError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("ads"), list) else None


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(v):
    if not isinstance(v, str):
        return None
    v = html.unescape(v).strip()
    return v or None


def record(a):
    slug = text(a.get("slug"))
    aid = text(a.get("id"))
    if not slug or not SLUG.match(slug) or not aid:
        return None
    title, t1 = scrub(text(a.get("title")))
    employer, t2 = scrub(text(a.get("details")))
    via = (a.get("isJobAd") or {}).get("apply_via") if isinstance(a.get("isJobAd"), dict) else None
    channels = sorted({CHANNELS[k] for k in via if k in CHANNELS}) if isinstance(via, dict) else []
    cat = a.get("category") if isinstance(a.get("category"), dict) else {}
    took = t1 + t2
    r = {"source": "ikman-jobs", "country": "LK", "ledger_id": f"ikman-jobs:{aid}", "id": aid, "url": AD.format(slug),
         "title": title, "employer": None if employer == "Private Poster" else employer, "category": text(cat.get("name")),
         "location": text(a.get("location")), "age": text(a.get("timeStamp")), "apply_channels": channels or None,
         "top_ad": bool(a.get("isTopAd"))}
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    seen, out, total, unread, failed, pages = set(), [], None, 0, None, 0
    for n in range(1, a.pages + 1):
        code, body = get(page_url(n))
        data = data_of(body) if code == 200 else None
        if n == 1 and data is None:
            sleep(RETRY_WAIT)
            code, body = get(page_url(n))
            data = data_of(body) if code == 200 else None
            if data is None:
                die(f"{LIST}: " + (f"HTTP {code}" if code != 200 else "no `initialData` with the ads — the page changed shape") + ".")
        if data is None:
            failed = f"page {n}: " + (f"HTTP {code}" if code != 200 else "no `initialData`")
            break
        pages += 1
        if total is None:
            p = data.get("paginationData") if isinstance(data.get("paginationData"), dict) else {}
            total = p.get("total") if isinstance(p.get("total"), int) else None
        if not data["ads"]:
            break
        for ad in data["ads"]:
            r = record(ad) if isinstance(ad, dict) else None
            if r is None:
                unread += 1
            elif r["id"] not in seen:
                seen.add(r["id"])
                out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{pages} page(s) read, {len(out)} distinct job ad(s)" + (f", **{unread} unreadable**" if unread else "")
         + f" — a declared sample (--pages {a.pages}); the site states total {total if total is not None else '(none)'}, never this run's denominator"
         + (f"; {a.limit} printed under --limit" if a.limit else "") + ". The posters' telephone numbers are never emitted.")
    if failed or unread:
        if failed:
            note(f"**page failed** — {failed}")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="ikman.lk Jobs (Sri Lanka) — the newest job ads; never the posters' telephone numbers.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest job ads, page by page")
    s_.add_argument("--pages", type=int, default=4)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        p.error("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
