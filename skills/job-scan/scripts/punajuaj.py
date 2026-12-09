#!/usr/bin/env python3
"""PunaJuaj (`www.punajuaj.com`, Albania) — the board's whole list, walked page by page as its
server renders it, against the count the page states.

  punajuaj.py list [--max-age DAYS] [--pages N] [--limit N]

THE RULES: `www.punajuaj.com/robots.txt` withholds `/wp-admin/` only (2026-12-08); `/` and
`/page/N/` are open, no `Crawl-delay`.

THE PAGES: the home page IS the list («Jobs – PunaJuaj.com», WordPress theme noo-jobmonster):
`/` then `/page/N/`, 30 cards `<article class="loadmore-item noo_job …">` each, under
«Showing 1–30 of <count> jobs». Page 1 also carries a carousel of 4 FEATURED cards
(`nextajax-item`), outside the counted list: never read. Each card gives its link
(`/jobs/<slug>/`), the post id (`post-<id>`), the title (`h3.loop-item-title`), the employer
(`span.job-company`), the places, the type, the category and a relative date («6 days ago»).

THE RECORD: id, link, title and employer (scrubbed of contacts), places, type, category, and
`posted` from «N minutes/hours/days ago» and the run's UTC date; «N weeks/months/years ago»
is too coarse for a date and is kept as `posted_label`. The ad page is never opened; logos and
the bookmark/share tools never leave.

THE WINDOW (#1853, the pilot's decision of 2026-12-08): the list keeps ads «6 years ago» — 572
of 664 were months or years old on the first run. Only ads at most `--max-age` days old (60 by
default) are EMITTED; the older are counted by their form («weeks», «months», «years») and
printed, never emitted. A coarse form is judged by its MAXIMAL age (the pilot's (b), same day):
«N weeks» spans 7N to 7N+6 days, «N months» 30N to 30N+29, «N years» 365N to 365N+364 — it
is emitted only when the whole span fits the window, so rounding never lets one past it
(«1 month ago», ≤ 59 days, is emitted at 60; «2 months ago», 60 to 89, is not). An ad with no
date at all is emitted, and counted as undated.

THE WITNESS: the stated count against the distinct ads read — equal, short or over — on the
whole walk, before the window. With `--pages N`, a declared sample of the first N pages.

Measured for #1853, 2026-12-08.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "www.punajuaj.com"
BASE = "https://www.punajuaj.com"
MAX_PAGES = 80
MAX_AGE = 60
UNIT = {"week": 7, "month": 30, "year": 365}  # days per unit of a coarse form
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: datetime.datetime.now(datetime.timezone.utc).date()  # noqa: E731
CARD = re.compile(r'<article class="loadmore-item noo_job[^"]*\bpost-(\d+)\b[^"]*"[^>]*>')
STATED = re.compile(r"Showing\s+(\d+)\s*(?:&ndash;|–|-)\s*(\d+)\s+of\s+(\d+)\s+jobs?")
LINK = re.compile(r'<h3 class="loop-item-title">\s*<a href="(https://www\.punajuaj\.com/jobs/[^"/?#]+/)"[^>]*>(.*?)</a>', re.S)
AGO = re.compile(r">\s*(\d+)\s+(minute|hour|day)s?\s+ago\s*<")
LABEL = re.compile(r">\s*(\d+\s+(?:week|month|year)s?\s+ago)\s*<")
COARSE = re.compile(r"(\d+)\s+(week|month|year)s?\s+ago")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# AL: mobile «06X XXX XXXX», fixed «04 XXX XXXX», +355 — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[punajuaj] {msg}", file=sys.stderr)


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


def cards(body):
    """The counted cards of a page: (post id, block up to the next card)."""
    marks = list(CARD.finditer(body or ""))
    return [(m.group(1), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def span(cls, block):
    m = re.search(rf'<span class="{cls}"[^>]*>(.*?)</span>\s*(?:<span class="|</p>)', block, re.S)
    return text(m.group(1)) or None if m else None


def record(pid, block):
    link = LINK.search(block)
    if not link:
        return None
    took = []
    title, t1 = scrub(text(link.group(2)))
    employer, t2 = scrub(span("job-company", block))
    took = t1 + t2
    places = [text(x) for x in re.findall(r'href="https://www\.punajuaj\.com/job-location/[^"]*"><em>(.*?)</em>', block)]
    r = {"source": "punajuaj", "country": "AL", "ledger_id": f"punajuaj:{pid}", "id": pid, "url": link.group(1),
         "title": title, "employer": employer, "place": ", ".join(places) or None,
         "type": span("job-type", block), "category": span("job-category", block), "posted": None}
    m = AGO.search(block)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        r["posted"] = (today() - datetime.timedelta(days=n if unit == "day" else 0)).isoformat()
    else:
        lab = LABEL.search(block)
        if lab:
            r["posted_label"] = lab.group(1)
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def max_age(r):
    """The ad's age in days at MOST — exact for a dated card, the top of the span for «N months
    ago» (30N+29) — or None when the card dates nothing."""
    if r.get("posted"):
        return (today() - datetime.date.fromisoformat(r["posted"])).days
    m = COARSE.fullmatch(r.get("posted_label") or "")
    return (int(m.group(1)) + 1) * UNIT[m.group(2)] - 1 if m else None


def cmd_list(a):
    rows, stated, pages, failed, stale = {}, None, 0, [], 0
    last = min(a.pages, MAX_PAGES) if a.pages else MAX_PAGES
    page = 1
    while page <= last:
        url = BASE + "/" if page == 1 else f"{BASE}/page/{page}/"
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and page == 1:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200:
            if page == 1:
                die(f"{url}: HTTP {code} — the list is the run's spine.")
            failed.append(f"page {page}: HTTP {code}")
            break
        if page == 1:
            m = STATED.search(body)
            stated = int(m.group(3)) if m else None
            if not found and stated != 0:
                die(f"{url}: no card and no stated zero — the page changed shape.")
        pages += 1
        if stated == 0:
            break  # a stated zero is the board's state
        new = 0
        for pid, block in found:
            r = record(pid, block)
            if r and r["id"] not in rows:
                rows[r["id"]] = r
                new += 1
        if not new:
            stale = page
            break
        if stated is not None and len(rows) >= stated:
            break
        page += 1
    out = list(rows.values())
    kept, older, undated = [], {}, 0
    for r in out:
        age = max_age(r)
        if age is None:
            undated += 1
        elif age > a.max_age:
            unit = COARSE.fullmatch(r.get("posted_label") or "")
            key = f"«{unit.group(2)}s»" if unit else "dated"
            older[key] = older.get(key, 0) + 1
            continue
        kept.append(r)
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    if stated is None:
        verdict = "the page states no count"
    elif a.pages and len(out) < stated and not failed and not stale:
        verdict = f"a SAMPLE of the first {pages} page(s) of the {stated} the page states"
    elif len(out) == stated:
        verdict = f"the page states {stated} — equal"
    else:
        verdict = f"the page states {stated} — **{'short' if len(out) < stated else 'over'} by {abs(stated - len(out))}**"
    note(f"{pages} page(s) of the list: {len(out)} distinct ad(s) read; {verdict}"
         + (f"; page {stale} brought nothing new" if stale else "") + ". "
         + f"**{len(kept)} emitted** (at most {a.max_age} day(s) old"
         + (f", {undated} of them undated" if undated else "") + ")"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + ("; **older, counted and never emitted: " + ", ".join(f"{n} {k}" for k, n in sorted(older.items())) + f" — {sum(older.values())} in all**"
            if older else "") + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="PunaJuaj (Albania) — every page of the board's list, against its stated count; no ad page, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list (or its first N pages)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"emit only ads at most this many days old (default {MAX_AGE}); a coarse «N months ago» counts as its maximal age, 30N+29 days")
    s_.add_argument("--pages", type=int, help="a declared sample: the first N pages only")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
