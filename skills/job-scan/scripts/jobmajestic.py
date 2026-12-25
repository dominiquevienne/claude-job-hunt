#!/usr/bin/env python3
"""Malaysia, Job Majestic (`www.jobmajestic.com`) — the job list in English, walked page by page the way its own pager
walks it (#2854).

  jobmajestic.py list [--pages N] [--limit N]

THE ROUTE (measured 2026-12-24 11:04–11:07Z): the root links `/en/job-vacancy`, the list — 10 cards a page, newest first,
no count stated, no JSON-LD. Its pager is `<div id="job-list-pagination" data-url="/en/job-vacancy">` with buttons whose
`value` is a page number; the page's own script (`job-search-page.bundle.js`) asks `GET <data-url>/<n>` and the browser
then shows that address. Read as a page, `/en/job-vacancy/2` answers 200 with 10 more cards and a pager whose current
button is 2. So the walk is `/en/job-vacancy`, then `/en/job-vacancy/<n>` for the `next` value each page's own pager
names, until the next button is disabled, a page brings no new card, or `--pages` (default 30). Nothing else is ever
asked: never the terms or privacy pages, `/*/auth/`, `/rf/` (the rules refuse them), an advert page, a company page.

THE CARD: `data-job-id`, `data-is-external`, the title, the employer, a place, a salary as printed. **External cards**
(`data-is-external="true"`: adverts the board syndicates, whose logo links Hiredly with a utm) are emitted, marked
`external: true`, with the board's own `/en/job/e/<id>` address — never the third party's link. **The place can be a full
street address** («(On Site) 47, JALAN …, 52100 Kepong, Kuala Lumpur, Malaysia»): only the last two parts before the
country are kept, a leading postcode removed, and any part that still carries a digit or a street word is dropped; the
«(On Site)» / «(Remote)» / «(Hybrid)» prefix becomes `work_mode`.

THE TERMS (read from the owner's PDF, 2026-12-24, Q93): no clause on robots, scraping or AI; the Use License grants
«personal, non-commercial transitory viewing only» — a candidate's own search is personal use (Q85). No-clause, on.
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
from _ua import TOKEN, ua_for

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

HOST = "www.jobmajestic.com"
BASE = f"https://{HOST}"
LIST = f"{BASE}/en/job-vacancy"
PAGE = re.compile(re.escape(LIST) + r"(?:/([2-9]|[1-9]\d{1,3}))?")
AGENTS = ("claude-user",)

CARD = re.compile(r'<div class="card job-card[^"]*"[^>]*data-job-id="(\d{1,9})" data-is-external="(true|false)"[^>]*>'
                  r'(.*?)(?=<div class="card job-card|<div id="job-list-pagination"|\Z)', re.S)
LINK = re.compile(r'<a href="([^"]+)"[^>]*class="stretched-link job-detail-link')
TITLE = re.compile(r'<p class="fw-bold mb-1 text-break">(.*?)</p>', re.S)
EMPLOYER = re.compile(r'<div class="d-flex flex-column gap-2 fs-7">\s*<div>\s*<a [^>]*>(.*?)(?:<i |</a>)', re.S)
PLACE = re.compile(r'<i class="bi bi-geo-alt[^"]*"></i>\s*<p class="card-text[^"]*">(.*?)</p>', re.S)
SALARY = re.compile(r'<i class="bi bi-cash-coin[^"]*"></i>\s*<p class="card-text[^"]*">(.*?)</p>', re.S)
PAGER = re.compile(r'<div id="job-list-pagination"[^>]*data-url="/en/job-vacancy"[^>]*>(.*?)</div>', re.S)
NEXT = re.compile(r'<button type="button" value="(\d{1,4})" class="next-btn d-grid[^"]*"(\s+disabled)?')
CURRENT = re.compile(r'<button type="button" value="(\d{1,4})" aria-current="true" class="current-btn')
MODE = re.compile(r"^\((On Site|Remote|Hybrid)\)\s*", re.I)
STREET = re.compile(r"\d|\b(?:jalan|jln|lorong|lot|no\.?|blok|block|taman|lebuh|persiaran|lebuhraya|kaw|kawasan|unit|level|"
                    r"tingkat|wisma|menara|plaza|street|road|avenue|floor|suite)\b", re.I)

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobmajestic] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}/{n}"


def asked(url):
    return PAGE.fullmatch(url or "") is not None


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=AGENTS)
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not asked(url):
        die(f"{url}: not a page of the job list — never sent", EXIT_REFUSED)
    return a


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def place_of(raw):
    """`(work_mode, place)`: the city or state, never the street (pilot, 2026-12-24)."""
    t = text(raw)
    if not t:
        return None, None
    m = MODE.match(t)
    mode = m.group(1).lower().replace("on site", "on-site") if m else None
    t = MODE.sub("", t)
    parts = [p.strip() for p in t.split(",") if p.strip()]
    if parts and parts[-1].lower() == "malaysia":
        parts = parts[:-1]
    kept = []
    for p in parts[-2:]:
        p = re.sub(r"^\d{5}\s+", "", p)
        if p and not STREET.search(p) and p not in kept:
            kept.append(p)
    return mode, ", ".join(kept) or None


def cards(body):
    out = []
    for m in CARD.finditer(body or ""):
        ident, ext, c = m.group(1), m.group(2) == "true", m.group(3)
        t, e, pl, s, ln = TITLE.search(c), EMPLOYER.search(c), PLACE.search(c), SALARY.search(c), LINK.search(c)
        if ext:
            url = f"{BASE}/en/job/e/{ident}"
        else:
            href = urllib.parse.urljoin(BASE, htmlmod.unescape(ln.group(1))) if ln else None
            p = urllib.parse.urlsplit(href or "")
            url = href if p.scheme == "https" and p.netloc == HOST and p.path.endswith(f"-{ident}") and not p.query else None
        mode, place = place_of(pl.group(1)) if pl else (None, None)
        out.append({"source": "jobmajestic", "country": "MY", "id": ident,
                    "ledger_id": f"jobmajestic:{'e' if ext else ''}{ident}", "url": url, "external": ext,
                    "title": text(t.group(1)) if t else None, "employer": text(e.group(1)) if e else None,
                    "place": place, "work_mode": mode, "salary": text(s.group(1)) if s else None, "language": "en"})
    return out


def next_page(body, n):
    """The next page number this page's own pager names, or None."""
    p = PAGER.search(body or "")
    if not p:
        return None
    cur = CURRENT.search(p.group(1))
    nx = NEXT.search(p.group(1))
    if not cur or int(cur.group(1)) != n or not nx or nx.group(2) or int(nx.group(1)) != n + 1:
        return None
    return n + 1


def cmd_list(a, get=fetch):
    if a.pages < 1:
        die("--pages must be at least 1")
    seen, rows, n, why, broken = set(), [], 1, None, 0
    while True:
        code, body = get(page_url(n))
        if code != 200:
            if n == 1:
                die(f"{page_url(n)}: HTTP {code}")
            why = f"page {n} answered HTTP {code}"
            break
        found = cards(body)
        if n == 1 and not found:
            die(f"{LIST}: HTTP 200 and no job card — the page changed shape.", EXIT_PARTIAL)
        new = []
        for r in found:
            if r["id"] in seen:             # a card can recur on one page and across pages
                continue
            seen.add(r["id"])
            new.append(r)
            if r["title"] and r["url"] and r["employer"]:
                rows.append(r)
            else:
                broken += 1
        if not new:
            why = f"page {n} brought no new card"
            break
        nxt = next_page(body, n)
        if nxt is None:
            why = f"page {n}'s pager names no next page"
            break
        if n >= a.pages:
            why = f"--pages {a.pages} reached (the pager names page {nxt})"
            break
        n = nxt
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    ext = sum(1 for r in rows if r["external"])
    note(f"{len(rows)} job(s) read on {n} page(s), {ext} of them external (syndicated, marked) — {why}; "
         "the board states no total" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title, address or employer).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Malaysia, Job Majestic: the job list, page by page as its own pager walks it.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the job list, newest first")
    s_.add_argument("--pages", type=int, default=30, help="pages of 10 at most (default 30)")
    s_.add_argument("--limit", type=int, help="print only the first N")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
