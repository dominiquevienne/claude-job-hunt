#!/usr/bin/env python3
"""Jobs Eswatini (`jobs.eswazi.org`, Eswatini): a local board — public bodies, banks, sugar and forestry firms,
schools — read over HTTP through the list's own endpoint. Issue #2728.

  jobseswazi.py list [--limit N]

THE RULES (`robots.txt`, 200, 370 B, 2026-12-22): `*` refuses the WooCommerce internals and `/wp-admin/` only (the
WordPress + WooCommerce default); two sitemaps declared; no crawl delay. 2 s is ours. Claude-User.

THE TERMS: the site links no terms of use, only a privacy policy (`/privacy-policy/`, read 2026-12-22), which holds no
clause on robots, scraping, automated access, copying or AI. `none-found`.

THE LIST IS THE PAGE'S OWN ENDPOINT (Q60: a public POST the page sends itself, no key, no sign-in, may be replayed).
`/find-a-job/` is WP Job Manager rendered by script: its config writes `ajax_url: /jm-ajax/%%endpoint%%/`, the
plugin's `ajax-filters.js` fills it with `get_listings` and POSTs; the shortcode writes `data-per_page="10"`,
`data-orderby="featured"`, `data-order="DESC"`. Those four values and the page number are all that is sent — no
filter of ours. The answer is JSON: `max_num_pages` and `html`, the cards. The walk goes to `max_num_pages`; a short
page before it, a failed page, or a card that does not read is a partial run (exit 6).

THE CARD: the job page, the title (`h3`), the organisation, the place, the contract, «Closes: <Month d, yyyy>» (not
always written) and `<time datetime>`, the posting date. A card the site lists with an EMPTY title is the one case
where the job page itself is requested: its JobPosting `title` is read, never a title made from the address. When
that is empty too (the site's own, 2026-12-22: `"title":""`, `<title>-</title>`), the job is counted and named, not
emitted, and does not make the run partial. A job
past its closing date is counted and not emitted; one with no closing date posted more than 60 days ago is emitted
and counted as likely stale.

THE RECORD: the job page (also the id), title, organisation, place, contract, posted, closes.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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

HOST = "jobs.eswazi.org"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jm-ajax/get_listings/"
FORM = {"per_page": 10, "orderby": "featured", "order": "DESC"}   # the shortcode's own data-* values
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 50
CARD_RE = re.compile(r'(?s)<li class="post-\d+ job_listing\b.*?</a>\s*</li>')
JOB_RE = re.compile(r'^https://jobs\.eswazi\.org/job/[a-z0-9][a-z0-9-]*/$')
LDJSON_RE = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobseswazi] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url, form=None):
    """The list endpoint (POST of the page's own values) or one job page (GET); nothing else is sent."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST or parts.query:
        die(f"{url}: not {HOST}, or a query — never sent", EXIT_REFUSED)
    if form is not None:
        if url != LIST or set(form) != set(FORM) | {"page"} or any(form[k] != v for k, v in FORM.items()):
            die(f"{url}: only the page's own list values are POSTed — never sent", EXIT_REFUSED)
    elif not JOB_RE.match(url):
        die(f"{url}: only the list endpoint and a job page are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    headers = {"User-Agent": ua_for(TOKEN), "Accept": "application/json" if form is not None else "text/html"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        with _gated.urlopen(urllib.request.Request(wire_url(url), data=data, headers=headers), timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def field(block, pattern):
    m = re.search(pattern, block, re.S)
    return (text(m.group(1)) or None) if m else None


def closes(s):
    try:
        return dt.datetime.strptime(s, "%B %d, %Y").date().isoformat() if s else None
    except ValueError:
        return None


def card(block):
    """The card's record, with `title` None when the site lists it untitled; None when the card does not read."""
    m = re.search(r'<a href="([^"]+)"', block)
    if not m or not JOB_RE.match(m.group(1)):
        return None
    url = m.group(1)
    when = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})', block)
    return {"source": "jobseswazi", "country": "SZ", "ledger_id": f"jobseswazi:{url.rstrip('/').rsplit('/', 1)[1]}",
            "id": url, "title": field(block, r"<h3>(.*?)</h3>"),
            "employer": field(block, r'<div class="company">\s*<strong>(.*?)</strong>'),
            "place": field(block, r'<div class="location">(.*?)</div>'),
            "contract": field(block, r'<li class="job-type[^"]*">(.*?)</li>'),
            "posted": when.group(1) if when else None,
            "closes": closes(field(block, r'<li class="application-deadline[^"]*">\s*<label>[^<]*</label>(.*?)</li>')),
            "url": url}


def posted_title(page):
    """The JobPosting `title` of a job page, or None."""
    for blob in LDJSON_RE.findall(page):
        try:
            d = json.loads(blob)
        except ValueError:
            continue
        for x in (d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict) and x.get("@type") == "JobPosting" and text(str(x.get("title") or "")):
                return text(str(x["title"]))
    return None


def cmd_list(a):
    on = today()
    page, last, failed, records, read = 1, None, [], [], 0
    while (last is None or page <= last) and page <= MAX_PAGES:
        code, body = request(LIST, dict(FORM, page=page))
        try:
            d = json.loads(body) if code == 200 else None
        except ValueError:
            d = None
        if not isinstance(d, dict) or "max_num_pages" not in d:
            if last is None:
                die(f"{LIST} page 1: " + (f"HTTP {code}" if code != 200 else "no `max_num_pages` in the answer"),
                    EXIT_PARTIAL)
            failed.append(f"page {page} ({code})")
            page += 1
            continue
        last = last if last is not None else int(d["max_num_pages"])
        read += 1
        blocks = CARD_RE.findall(d.get("html") or "")
        if not blocks and page == 1:
            die(f"{LIST}: `max_num_pages` {last} and no card on page 1 — INDETERMINATE, not a zero.", EXIT_PARTIAL)
        if page < last and len(blocks) < FORM["per_page"]:
            failed.append(f"page {page}: {len(blocks)} card(s) of {FORM['per_page']}")
        records += [card(b) for b in blocks]
        page += 1
    seen, emitted, closed, stale, undated, bad, untitled = set(), 0, 0, 0, 0, 0, 0
    for r in records:
        if r is None:
            bad += 1
            continue
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if r["closes"] and r["closes"] < on.isoformat():
            closed += 1
            continue
        if not r["title"]:                       # listed untitled: the job page's own JobPosting gives it
            code, page_html = request(r["url"])
            r["title"] = posted_title(page_html) if code == 200 else None
            if not r["title"]:
                untitled += 1
                continue
        if not r["closes"]:
            undated += 1
            if r["posted"] and (on - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                stale += 1                       # emitted all the same, and said: the rule for weak boards
        if a.limit and emitted >= a.limit:
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    note(f"{read} of {last} list page(s) read, {len(seen)} distinct: "
         f"{emitted} emitted, {closed} past their closing date (not emitted), {undated} with no closing date ({stale} "
         f"of them posted more than {STALE_DAYS} days ago, likely stale), {untitled} the site left untitled even on their "
         f"own page (not emitted), "
         f"{bad} card(s) that do not read; the list states no count")
    if failed:
        note("gaps: " + "; ".join(failed))
    if last is not None and last > MAX_PAGES:
        note(f"stopped at {MAX_PAGES} of {last} pages")
    if failed or bad or (last is not None and last > MAX_PAGES):   # an untitled job is the site's own, not ours
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobs Eswatini — the list's own endpoint. Issue #2728.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every job on the list, closed ones counted and set aside")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
