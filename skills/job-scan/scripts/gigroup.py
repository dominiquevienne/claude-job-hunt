#!/usr/bin/env python3
"""Gi Group Italia (`www.gigroup.it`) — the agency's own offers list, against the total it states.

  gigroup.py jobs [--limit N]

THE LIST STATES ITS TOTAL

`/offerte-lavoro/` is rendered server-side (WordPress) and says «Guarda le nostre
**4299** offerte di lavoro» (2026-12-08); its pager writes `?npage=2` … `?npage=215`,
twenty adverts a page (the last held 19: 214 × 20 + 19 = 4 299). `jobs` walks the
pages until the stated total is reached and reports what it read against it.

**Highlighted adverts («In evidenza», `featured-job`) head page 1** and may recur;
the sweep keys on the offer number and counts a repeat as a repeat.

**Training courses are listed among the offers and counted in the total**
(`/corsi-dettaglio/…`, 162 of 4 299 on 2026-12-08): read, flagged `course`.

EACH CARD

`<article class="ggp-job-item">`: the title in `<h2>`; the address
`/offerte-lavoro-dettaglio/<slug>/<offer number>/` (digits, or a letter and digits
for a second source: «A1818»); a `data-job` attribute whose
JSON names the codified role, the sector, the professional area and the province
— **written inside single quotes with the title's apostrophes left raw**
(«ATTIVITA' DIDATTICHE»), so it is read up to its closing `}'>`, never up to the
first quote; the tags (area, contract, shifts); «Luogo di lavoro»; «Modalità»;
«Annuncio pubblicato N giorni fa». No free text is carried, so no contact can be.

The rules (`*`) refuse none of these paths and set no `Crawl-delay` — the
`Crawl-delay: 120` in the file belongs to `Bingbot`'s group alone. 2 s are ours.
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

HOST = "www.gigroup.it"
LIST = f"https://{HOST}/offerte-lavoro/"
PAGE_SIZE = 20                       # what the site's own pager steps by
TOTAL = re.compile(r"Guarda le nostre\s*(?:<[^>]+>\s*)*([\d.]+)\s*(?:<[^>]+>\s*)*offerte")
ARTICLE_SPLIT = re.compile(r'<article class="ggp-job-item')
# The offer number is digits («1329609») or, for a second source (`ggp-job-source-a`), a letter
# and digits («A1818», 2026-12-08): a digits-only key lost one card of page 1.
# **The list mixes in TRAINING COURSES** (`/corsi-dettaglio/formazione-<città>-<title>/<id>/`), counted in
# its stated total: 162 of the 4 299 on 2026-12-08, grouped around pages 60–72. They are read and
# flagged `course`, never counted as unreadable nor passed off as offers.
HREF = re.compile(r'href="(?:https://www\.gigroup\.it)?(/(offerte-lavoro|corsi)-dettaglio/[^"/]+/([A-Za-z]?\d+)/)"')
TITLE = re.compile(r'(?s)<h2 class="ggp-job-item-title">(.*?)</h2>')
DATA_JOB = re.compile(r"data-job='(\{.*?\})'>", re.S)
TAG = re.compile(r'(?s)<div class="job-tag\s*">(.*?)</div>')
META = re.compile(r'(?s)<span class="visually-hidden">([^<:]+):</span>\s*<span>(.*?)</span>')
DAYS = re.compile(r"Annuncio pubblicato (\d+) giorn")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1079: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08
# (see the card): title, url, ledger_id filled on every advert the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gigroup] {msg}", file=sys.stderr)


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
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "it-IT,it;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def page_url(n):
    return LIST if n == 1 else f"{LIST}?npage={n}"


def rows_of(page):
    """[(offer number or None, record or None)] for each advert card of a list page."""
    out = []
    for body in ARTICLE_SPLIT.split(page)[1:]:
        body = body.split("</article>", 1)[0]
        href, title = HREF.search(body), TITLE.search(body)
        if not href or not title or not text(title.group(1)):
            out.append((None, None))
            continue
        oid = href.group(3)
        job = {}
        dj = DATA_JOB.search(body)
        if dj:
            try:
                job = json.loads(dj.group(1))
            except ValueError:
                job = {}
        meta = {text(k): text(v) for k, v in META.findall(body)}
        tags = [t for t in (text(x) for x in TAG.findall(body)) if t]
        days = DAYS.search(body)
        out.append((oid, {
            "source": "gigroup", "country": "IT",
            "ledger_id": f"gigroup:{oid}", "id": oid,
            "url": urllib.parse.urljoin(LIST, href.group(1)),
            "title": text(title.group(1)),
            "role": job.get("codifiedRole") or None,
            "sector": job.get("industry") or None,
            "area": job.get("professionalArea") or None,
            "province": job.get("province") or None,
            "location": meta.get("Luogo di lavoro") or None,
            "mode": meta.get("Modalità") or None,
            "tags": tags or None,
            "days_since_posted": int(days.group(1)) if days else None,
            "featured": "featured-job" in body[:120],
            "course": href.group(2) == "corsi",
        }))
    return out


def cmd_jobs(a):
    seen, emitted, bad, repeated, pages, total, failed = set(), 0, 0, 0, 0, None, None
    n = 1
    while True:
        url = page_url(n)
        code, page = fetch(url)
        if code != 200:
            failed = f"page {n}: HTTP {code}"
            break
        if total is None:
            t = TOTAL.search(page)
            if not t:
                die(f"{url}: no «Guarda le nostre N offerte» — the page changed; "
                    f"a misreading, not an empty board.", EXIT_PARTIAL)
            total = int(t.group(1).replace(".", ""))
        pages += 1
        got = rows_of(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for oid, rec in got:
            if rec is None:
                bad += 1
                continue
            if oid in seen:
                repeated += 1
                continue
            seen.add(oid)
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        n += 1
        if (n - 1) * PAGE_SIZE >= total or (a.limit and emitted >= a.limit):
            break
    short = (total or 0) - len(seen) if not a.limit else 0
    note(f"{pages} page(s) of {PAGE_SIZE} read; the list states {total}; {len(seen)} distinct, "
         f"{emitted} emitted, {repeated} repeated across pages, {bad} card(s) unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the list states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Gi Group Italia's job offers, through its own paged list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the list states, page by page, against its total")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
