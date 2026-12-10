#!/usr/bin/env python3
"""ΔΥΠΑ Hot Jobs (`www.dypa.gov.gr/hotjobs`, Greece) — the public employment service's list of job
offers, walked page by page as its server renders them, against the count the page states.

  dypa.py list [--limit N]

THE RULES: `dypa.gov.gr/robots.txt` (24 B on 2026-12-08) is `User-agent: *` / `Disallow:` —
everything open, no `Crawl-delay`.

THE PAGES: `/hotjobs` and `/hotjobs?page=N` (the address the page's own code writes), 15 offers
each, and `data-total-jobs="<count>"` on every page. Each offer is a `<div>` whose attributes
carry `data-job-id`, `data-job-code`, `data-category-name`, `data-nomos-name` (the prefecture)
and `data-city`; its title is the `h3`, with a relative date («42 ημέρες πριν»). NOT used: the
page's XHR routes (`/hotjobs-all-for-map`, `/hotjobs-load-more`), which answer a plain request
with an HTML page and no offer — the page's `X-Requested-With` header is not added. The
`/sendcv?job_code=…` link is the CV submission form: NEVER requested.

THE RECORD: id, code, link (the page that showed it, with the offer's own `job-desc-<id>`
anchor — never opened), title (scrubbed of contacts), category, prefecture, city, and the date
derived from «N ημέρες πριν» and the run's UTC date (another form is kept as `posted_label`).
The description is never emitted.

THE WITNESS: the stated count against the distinct offers read — equal, short or over.

Measured for #1848, 2026-12-08.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _open import Open, add_max_age, today_utc
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.dypa.gov.gr"
LIST = "https://www.dypa.gov.gr/hotjobs"
MAX_PAGES = 60
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: datetime.datetime.now(datetime.timezone.utc).date()  # noqa: E731
OFFER = re.compile(r'<div\b[^>]*\bdata-unique-id="[^"]*"[^>]*>')
TOTAL = re.compile(r'data-total-jobs="(\d+)"')
AGO = re.compile(r">\s*(\d+)\s+(ημέρα|ημέρες)\s+πριν\s*<")
LABEL = re.compile(r">\s*([^<>]{1,30}?\s+πριν)\s*<")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# GR: ten national digits (fixed «21X XXX XXXX», mobile «69X XXX XXXX») — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dypa] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def get(url):
    if "/sendcv" in url:
        raise ValueError(f"{url}: the CV submission form is never requested")
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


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


def attr(tag, name):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return html.unescape(m.group(1)).strip() or None if m else None


def offers(body):
    """The offer blocks of a page: (opening tag, block up to the next offer)."""
    marks = list(OFFER.finditer(body or ""))
    return [(m.group(0), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def record(tag, block, page_url):
    jid = attr(tag, "data-job-id")
    if not jid:
        return None
    h = re.search(r"<h3\b[^>]*>(.*?)</h3>", block, re.S)
    head = block[:block.find('id="job-desc-')] if 'id="job-desc-' in block else block
    title, took = scrub(text(h.group(1)) if h else None)
    r = {"source": "dypa", "country": "GR", "ledger_id": f"dypa:{jid}", "id": jid, "code": attr(tag, "data-job-code"),
         "url": f"{page_url}#job-desc-{jid}", "title": title, "category": attr(tag, "data-category-name"),
         "place": attr(tag, "data-nomos-name"), "city": attr(tag, "data-city"), "posted": None}
    m = AGO.search(head)
    if m:
        r["posted"] = (today() - datetime.timedelta(days=int(m.group(1)))).isoformat()
    else:
        lab = LABEL.search(head)
        if lab:
            r["posted_label"] = text(lab.group(1))
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    rows, stated, pages, failed, stale = {}, None, 0, [], 0
    page = 1
    while page <= MAX_PAGES:
        url = LIST if page == 1 else f"{LIST}?page={page}"
        code, body = get(url)
        found = offers(body) if code == 200 else []
        if code == 200 and not found and page == 1:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = offers(body) if code == 200 else []
        if code != 200:
            if page == 1:
                die(f"{url}: HTTP {code} — the list is the run's spine.")
            failed.append(f"page {page}: HTTP {code}")
            break
        if page == 1:
            m = TOTAL.search(body)
            stated = int(m.group(1)) if m else None
            if not found and stated != 0:
                die(f"{url}: no offer and no stated zero — the page changed shape.")
        pages += 1
        if stated == 0:
            break  # a stated zero is the board's state, not a page that brought nothing
        new = 0
        for tag, block in found:
            r = record(tag, block, url)
            if r and r["id"] not in rows:
                rows[r["id"]] = r
                new += 1
        if not new:
            stale = page
            break
        if stated is not None and len(rows) >= stated:
            break
        page += 1
    out = sorted(rows.values(), key=lambda r: -int(r["id"]))
    opened = Open(today_utc(), max_age=getattr(a, "max_age", 60))
    emitted = [r for r in out if opened.keep(r.get("closes"), r["posted"])]
    for r in emitted[:a.limit] if a.limit else emitted:
        print(json.dumps(r, ensure_ascii=False))
    if stated is None:
        verdict = "the page states no count"
    elif len(out) == stated:
        verdict = f"the page states {stated} — equal"
    else:
        verdict = f"the page states {stated} — **{'short' if len(out) < stated else 'over'} by {abs(stated - len(out))}**"
    note(f"{pages} page(s) of Hot Jobs: **{len(emitted)} emitted of {len(out)} distinct offer(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + f"; {verdict}"
         + (f"; page {stale} brought nothing new" if stale else "") + ".")
    note(opened.said())
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="ΔΥΠΑ Hot Jobs (Greece) — the public employment service's offers, every page its server renders, against its stated count; no CV form, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every offer of /hotjobs")
    s_.add_argument("--limit", type=int)
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
