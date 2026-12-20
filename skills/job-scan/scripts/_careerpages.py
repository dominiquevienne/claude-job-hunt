"""The list of a PageUp «career pages» site whose search page SERVES its rows in the HTML. Issues #2555, #2562.

Two Australian governments run their job search on this product, with the same markup, read 2026-12-20:
`search.jobs.wa.gov.au` (`wa_jobs.py`, 20 a page) and `careers.jobs.tas.gov.au` (`tas_jobs.py`, 30 a page).
Unlike the employers' sites of `pageup_careersite.py`, their `/jobs/search` writes the cards and the count
(«Displaying 1 - 20 of 583 in total») into the page. Their rules refuse `/jobs/search?query=` and set
`Crawl-delay: 5`, so the list is read WITHOUT a query, `/jobs/search?page=<n>` (from 1), and `--query` is
kept here on what the cards say.

A card is an `<article class="col-12 job-search-results-card-col">`: the title links to `/jobs/<slug>` on the
site's own host, and each fact is an icon whose `aria-label` names it, followed by a `<span>`. The closing
time is the one fact without a label («Closing at: Jan 1 2027 - 16:00 AWST» in WA, «Closing at: 6 Jan 2027 -
11:55pm AEDT» in Tasmania). The labels differ from one site to the other, so each adapter reads its own.
"""

import datetime
import html
import re
import sys

import _adverts
from _adverts import text

CARD = re.compile(r'<article class="col-12 job-search-results-card-col".*?</article>', re.S)
FIELD = re.compile(r'<i class="[^"]*"(?: aria-hidden="true")?(?: aria-label="([^"]*)")?[^>]*></i>\s*'
                   r'<span id="[^"]*">\s*(.*?)\s*</span>', re.S)
TOTAL = re.compile(r"Displaying <b>(\d+)(?:&nbsp;|\s)*-(?:&nbsp;|\s)*(\d+)</b> of <b>([\d,]+)</b> in total")
CLOSE = re.compile(r"^Closing at: (?:([A-Z][a-z]{2}) (\d{1,2})|(\d{1,2}) ([A-Z][a-z]{2})) (\d{4})\b")


def link(host):
    """The title's link to a job on `host`: `(slug, title)`."""
    return re.compile(r'<h3 class="card-title[^"]*">\s*<a id="[^"]*" href="https://' + re.escape(host)
                      + r'/jobs/([a-z0-9][a-z0-9-]{0,300})">(.*?)</a>', re.S)


def page_url(base, n):
    return base if n == 1 else f"{base}?page={n}"


def total_of(body):
    m = TOTAL.search(body or "")
    return int(m.group(3).replace(",", "")) if m else None


def closing(said):
    m = CLOSE.match(said or "")
    if not m:
        return None
    mon, day = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
    try:
        return datetime.datetime.strptime(f"{mon} {day} {m.group(5)}", "%b %d %Y").date().isoformat()
    except ValueError:
        return None


def facts(card):
    """`{label: [values]}`; the closing time is under the label ''."""
    out = {}
    for label, v in FIELD.findall(card):
        v = text(html.unescape(re.sub(r"<[^>]+>", " ", v)))
        if v:
            out.setdefault(label or "", []).append(v)
    return out


def title_of(m):
    return text(html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))) or None


def walk(a, get, today, reader, base, per, row_of, host):
    """Read the list to its stated count; emit each open job once; exit 6 on any card or page unread."""
    if _adverts.empty_queries(a.query):
        reader.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    seen = set()
    n = dict.fromkeys(("pages", "cards", "broken", "unread", "closed", "repeated", "asked", "emitted"), 0)
    stop, total = "the page cap", None
    for p in range(1, a.pages + 1):
        code, body = get(page_url(base, p))
        cards = CARD.findall(body) if code == 200 else []
        if p == 1:
            total = total_of(body) if code == 200 else None
        if not cards:
            if code != 200 or total is None:
                n["unread"] += 1
                stop = f"page {p}, HTTP {code}" + (", no count stated" if code == 200 else "")
            else:
                stop = "a page without a job: the end of the list"
            break
        n["pages"] += 1
        for c in cards:
            n["cards"] += 1
            r = row_of(c)
            if r is None:
                n["broken"] += 1
                if n["broken"] <= 5:
                    href = re.search(r'href="https://' + re.escape(host) + r'(/jobs/[^"]*)"', c)
                    reader.note(f"page {p}: a card that does not read -- "
                                + (href.group(1) if href else "no job address in it"))
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if _adverts.verdict(r, today) == "closed":
                n["closed"] += 1
                continue
            if a.query and not _adverts.wanted(f"{r['title']} {r['employer'] or ''} {r['field'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if total is not None and p * per >= total:
            stop = "the stated count"
            break
    if not n["pages"] and total != 0:
        reader.die(f"{base}: no page of the list read -- a misreading, not an empty board.")
    reader.note(f"{n['pages']} page(s) of {per} read, {n['cards']} card(s), stopped at {stop}; the site states "
                f"{total}; set aside: {n['closed']} closed, {n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} card(s) that do not read, {n['unread']} page(s) unread; "
                  f"**{n['emitted']} job(s) emitted**.")
    if n["broken"] or n["unread"]:
        sys.exit(_adverts.EXIT_PARTIAL)
