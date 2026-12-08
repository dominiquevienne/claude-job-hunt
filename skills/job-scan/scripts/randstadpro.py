#!/usr/bin/env python3
"""Randstad Professional France (`www.randstadprofessional.fr`, ex-Expectra) — the firm's
executive and specialist adverts, through the regional lists its own site renders.

  randstadpro.py jobs [--limit N]

THE BRAND MOVED

`www.expectra.fr` redirects every path to `www.randstadprofessional.fr` (2026-12-08). The new
host is a WordPress site, not the `randstadfr.py` platform, and its sitemap index names no job
file.

THE LISTS STATE THEIR TOTALS

`/offres/` links one list per region, `/emploi/<region>/id=7/`; the regions are READ from that
page, never written here. Each list is rendered server-side — «298 offre(s) d'emploi
Île-de-France» on 2026-12-08 — 20 `<article class="item">` a page, and its own «next» control
writes `?i=N` (`class="next" data-value="N"`). `jobs` walks each region until the count it
states is reached, a page brings nothing new, or the «next» control is gone, and reports each
region against its own count.

**The rules restrict some pagination forms on purpose** — `Disallow: /*?i=*id=*`,
`Disallow: /emploi/*&i=*/*i=`, facets and sorts. The form the page itself writes,
`/emploi/<region>/id=7/?i=N` (`id=` BEFORE `?i=`), matches none of them; every URL goes
through `allowed()` before it is sent, and a refusal stops the run.

EACH ADVERT

The reference in its address (`/offre/<ref>/<slug>/`), the title, the date («23 novembre
2026»), the place («Buc (78)»), the contract, the salary as written, the region of the list.
The teaser is the recruiter's text: **counted**, never copied. The `dataLayer` blob in the
click handler is not read.

No `Crawl-delay` is declared; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.randstadprofessional.fr"
INDEX = f"https://{HOST}/offres/"
# A region list carries `id=N`; `/emploi/deposer-mon-cv/` (the CV form) does not, so the pattern
# alone keeps it out — no exclusion list is needed.
REGION = re.compile(r'href="(https://www\.randstadprofessional\.fr/emploi/([a-z0-9-]+)/id=(\d+)/)"')
ARTICLE = re.compile(r'(?s)<article class="item[^"]*">(.*?)</article>')
HEADLINE = re.compile(r'(?s)<h2[^>]*>\s*<a href="(https://www\.randstadprofessional\.fr/offre/([^/"]+)/[^"]*)"[^>]*>(.*?)</a>')
DATE = re.compile(r'(?s)<span class="date">(.*?)</span>')
META = re.compile(r'(?s)<p>\s*<span[^>]*class="icon icon-([a-z]+)"[^>]*></span>(.*?)</p>')
TEASER = re.compile(r'(?s)<p class="description"[^>]*>(.*?)</p>')
STATED = re.compile(r"(\d[\d\s ]*)\s+offre\(s\) d.emploi")
NEXT = re.compile(r'class="next" data-value="(\d+)"')
MONTHS = {m: i for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                                      "août", "septembre", "octobre", "novembre", "décembre"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1110: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08:
# title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[randstadpro] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def iso(s):
    m = re.match(r"(\d{1,2})\s+([a-zéû]+)\s+(\d{4})$", (s or "").strip().lower())
    if not m or m.group(2) not in MONTHS:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"


def regions(page):
    """[(slug, list URL)] in the page's order, each once."""
    out, seen = [], set()
    for url, slug, _ in REGION.findall(page):
        if slug not in seen:
            seen.add(slug)
            out.append((slug, url))
    return out


def stated(page):
    m = STATED.search(text(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def adverts(page, region):
    """[(ref, record or None)] in the page's order."""
    out = []
    for body in ARTICLE.findall(page):
        head = HEADLINE.search(body)
        title = text(head.group(3)) if head else ""
        if not head or not title:
            out.append((None, None))
            continue
        ref = head.group(2)
        meta = {k: text(v) for k, v in META.findall(body)}
        date = DATE.search(body)
        teaser = TEASER.search(body)
        out.append((ref, {
            "source": "randstadpro", "country": "FR",
            "ledger_id": f"randstadpro:{ref}", "id": ref, "url": head.group(1),
            "title": title,
            "posted": iso(text(date.group(1))) if date else None,
            "location": meta.get("marker") or None,
            "contract": meta.get("contract") or None,
            "salary": meta.get("salary") or None,
            "region": region,
            # the recruiter's teaser: counted, never copied
            "description_chars": len(text(teaser.group(1))) if teaser else 0,
        }))
    return out


def walk_region(slug, url, get, seen, emit, limit_left):
    """Walk one region; return its report."""
    rep = {"region": slug, "stated": None, "pages": 0, "distinct": 0, "bad": 0, "failed": None}
    mine, n = set(), 1
    while True:
        page_url = url if n == 1 else f"{url}?i={n}"
        code, page = get(page_url)
        if code != 200:
            rep["failed"] = f"page {n}: HTTP {code}"
            break
        if rep["stated"] is None:
            rep["stated"] = stated(page)
            if rep["stated"] is None:
                rep["failed"] = "no «N offre(s) d'emploi» on page 1"
                break
        rep["pages"] += 1
        got = adverts(page, slug)
        new = 0
        for ref, rec in got:
            if rec is None:
                rep["bad"] += 1
                continue
            if ref in mine:
                continue
            mine.add(ref)
            new += 1
            if ref not in seen:
                seen.add(ref)
                if limit_left() > 0:
                    emit(rec)
        nxt = NEXT.search(page)
        if not new or len(mine) >= rep["stated"] or not nxt or int(nxt.group(1)) != n + 1 \
                or limit_left() <= 0:
            break
        n += 1
    rep["distinct"] = len(mine)
    return rep


def cmd_jobs(a, get=fetch):
    code, page = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}.")
    regs = regions(page)
    if not regs:
        die(f"{INDEX}: no `/emploi/<region>/id=N/` link — the page changed; nothing is guessed.",
            EXIT_PARTIAL)
    seen, emitted = set(), [0]

    def emit(rec):
        print(json.dumps(rec, ensure_ascii=False))
        emitted[0] += 1

    def left():
        return (a.limit - emitted[0]) if a.limit else 1

    reps = []
    for slug, url in regs:
        reps.append(walk_region(slug, url, get, seen, emit, left))
        if a.limit and emitted[0] >= a.limit:
            break
    short = [r for r in reps if r["failed"] or (not a.limit and r["distinct"] < (r["stated"] or 0))]
    bad = sum(r["bad"] for r in reps)
    note(f"{len(reps)} region list(s) of {len(regs)} read; stated in all: "
         f"{sum(r['stated'] or 0 for r in reps)}; {len(seen)} distinct across regions, "
         f"{emitted[0]} emitted, {bad} card(s) unreadable"
         + "".join(f"; **{r['region']}: {r['failed'] or str(r['distinct']) + ' of ' + str(r['stated'])}**"
                   for r in short) + ".")
    if not emitted[0]:
        sys.exit(EXIT_BROKEN)
    if short or bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(
        description="Randstad Professional France's adverts, through its regional lists.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert of every region, each list against its count")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
