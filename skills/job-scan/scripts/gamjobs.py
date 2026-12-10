#!/usr/bin/env python3
"""Gamjobs (`gamjobs.com`) — «Gambia's No. 1 Career & Workforce Solutions Platform», a WordPress JobMonster board, read on its own list.

  gamjobs.py list [--limit N]

THE LIST COUNTS ITSELF, AND THE JOB SITEMAP AGREES

`/jobs/` and `/jobs/page/N/` list the live `noo_job` posts, 20 a page, and
the list states «Showing 1–20 of 29 jobs» (2026-12-07 13:20 UTC). The job
sitemap the rules declare (`wp-sitemap-posts-noo_job-1.xml`) lists 29
addresses the same minute. The REST collection does not expose the type
(`/wp-json/wp/v2/noo_job` → 404). The walk stops on a page with no card or
no `/jobs/page/N+1/` link; the witness is the list's own «of N», printed
beside the distinct post ids.

**Two listed posts have no title at all** (`/jobs/38320/`, `/jobs/40287/`,
lastmods 2025-10 and 2026-04): they count against the board's «of N» and
are named, never emitted as offers.

THE RECORD, FROM THE CARD (`article.noo_job`): the post id (`post-<n>`),
title, the employer and its board page, the job types, the places
(«Banjul», «The Gambia»), the category, the posting time (`<time datetime>`)
and the closing date («24/12/2026»), with `expired` when the board still
lists a card past its own closing date (Chief Mechanic, closed 2026-07-03). Such a
card, and a tender, is counted and never emitted (#2168).
**Tenders are on the same list** —
«RFQ: …», «RFP: …» — and are marked `kind: tender` rather than mixed into
the jobs unannounced (the finding of `appels-doffres` elsewhere: a tender is
not a vacancy).

The card carries no contact; the board's «Send to friend» and bookmark tools
are never used. THE RULES (314 B) refuse to `*` only WooCommerce paths,
`add-to-cart` queries and `/wp-admin/`; the list is open, certain.
Redirects are re-gated (#1605).

Measured for #1552 (opened under #1371), 2026-12-07 13:19–13:25 UTC.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _sitemap import locs as sitemap_locs
from _ua import UA
from _zero import empty_first_page
from _open import Open, add_max_age, today_utc
import _gated  # #1607

HOST = "gamjobs.com"
BASE = "https://gamjobs.com"
LIST = BASE + "/jobs/"
PAGE = BASE + "/jobs/page/{page}/"
SITEMAP = BASE + "/wp-sitemap-posts-noo_job-1.xml"
CARD_RE = re.compile(r'(<article[^>]*class="[^"]*\bnoo_job\b[^"]*"[^>]*>.*?)</article>', re.S)
STATED_RE = re.compile(r"Showing\s+\d+\s*(?:&ndash;|–|-)\s*\d+\s+of\s+(\d+)\s+jobs?", re.I)
TENDER_RE = re.compile(r"^\s*(?:RFQ|RFP|EOI|ITB|IFB|Tender|Request for (?:Quotations?|Proposals?)|Expression of Interest)\b", re.I)

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 27 of the
# 27 records emitted on 2026-12-07 13:24 UTC (29 cards, 2 untitled and not emitted).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gamjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9", "Accept-Language": "en"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def iso(d):
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", d or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def cards(body):
    out = []
    for c in CARD_RE.findall(body or ""):
        pid = re.search(r"\bpost-(\d+)\b", c)
        t = re.search(r'<h3 class="loop-item-title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', c, re.S)
        if not pid or not t:
            continue
        emp = re.search(r'<span class="job-company"[^>]*>\s*<a href="([^"]+)">(.*?)</a>', c, re.S)
        types = [text(x) for x in re.findall(r'<span class="job-type">(.*?)</span>\s*</a>', c, re.S)]
        locs = [text(x) for x in re.findall(r'href="https://gamjobs\.com/job-location/[^"]+"><em>(.*?)</em>', c)]
        cats = [text(x) for x in re.findall(r'href="https://gamjobs\.com/job-category/[^"]+"[^>]*>(.*?)</a>', c, re.S)]
        posted = re.search(r'<time class="entry-date" datetime="([^"]+)"', c)
        closing = re.search(r'<span class="job-date__closing">(.*?)</span>', c, re.S)
        title = text(t.group(2))
        out.append({
            "source": "gamjobs", "country": "GM", "ledger_id": f"gamjobs:{pid.group(1)}", "id": pid.group(1),
            "url": t.group(1).strip(),
            "title": title,
            "kind": "tender" if title and TENDER_RE.search(title) else "job",
            "employer": text(emp.group(2)) if emp else None,
            "employer_url": emp.group(1) if emp else None,
            "types": [x for x in types if x],
            "places": [x for x in locs if x],
            "categories": [x for x in cats if x],
            "posted": posted.group(1) if posted else None,
            "closes": iso(text(closing.group(1))) if closing else None,
        })
        r = out[-1]
        # a card the board still lists after its own closing date (Chief Mechanic, closed 2026-07-03)
        r["expired"] = bool(r["closes"] and r["closes"] < today_utc().isoformat())
    return out


def th(n):
    return f"{n:,}".replace(",", " ")


def cmd_list(a):
    rows, seen, raw, stated, page = [], set(), 0, None, 1
    while True:
        url = LIST if page == 1 else PAGE.format(page=page)
        code, body = get(url)
        if code == 404 and page > 1:
            break
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        items = cards(body)
        if page == 1:
            m = STATED_RE.search(body)
            stated = int(m.group(1)) if m else None
            if not items:
                die(empty_first_page("gamjobs", "", "job", where=url), EXIT_PARTIAL)
        if not items:
            break
        raw += len(items)
        for it in items:
            if it["id"] in seen:
                continue
            seen.add(it["id"])
            rows.append(it)
        if PAGE.format(page=page + 1) not in body:
            break
        page += 1
    # the board lists posts with no title at all (`/jobs/38320/`, `/jobs/40287/` on 2026-12-07):
    # counted against its «of N», never emitted as offers
    untitled = [r for r in rows if not r["title"]]
    opened, titled = Open(today_utc(), max_age=getattr(a, "max_age", 60)), [r for r in rows if r["title"]]
    tenders = sum(1 for r in titled if r["kind"] == "tender")
    emitted = [r for r in titled if r["kind"] != "tender" and opened.keep(r["closes"], r["posted"])]
    for r in emitted[:a.limit] if a.limit else emitted:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s) over {page} page(s); **{len(rows)} distinct post id(s)**, {len(emitted)} emitted"
         + (f", {a.limit} printed under --limit" if a.limit else "") + ".")
    note(f"{tenders} tender(s) counted, not emitted; {opened.said()}")
    if untitled:
        note(f"{len(untitled)} post(s) the board lists without a title — counted, not emitted: "
             + ", ".join(r["url"] for r in untitled[:5]) + ".")
    if stated is None:
        note("page 1 states no «of N jobs» — no witness this run.")
        return
    n = len(rows)
    if n == stated:
        note(f"{th(n)} distinct post(s) read, the board states {th(stated)} — equal.")
    else:
        note(f"{th(n)} distinct post(s) read, the board states {th(stated)} — {th(abs(stated - n))} "
             + ("short" if stated > n else "more than it states") + ".")
    code, xml = get(SITEMAP)
    if code == 200:
        listed = {u.strip() for u in sitemap_locs(xml) if "/jobs/" in u}
        note(f"the job sitemap lists {th(len(listed))} address(es); {th(len(listed & {r['url'] for r in rows}))} of them on the list.")


def main():
    p = argparse.ArgumentParser(description="Gamjobs — the WordPress JobMonster list /jobs/, 20 a page; the list's own «of N» is the witness, the job sitemap the second document.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every live job and tender — /jobs/ and /jobs/page/N/")
    s.add_argument("--limit", type=int)
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
