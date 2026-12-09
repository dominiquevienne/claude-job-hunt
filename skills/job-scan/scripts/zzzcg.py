#!/usr/bin/env python3
"""Zavod za zapošljavanje Crne Gore (`www.zzzcg.me`, Montenegro's public employment service) —
the vacancy list, every page, through the page's own pager, inside an age window.

  zzzcg.py list [--max-age DAYS] [--pages N] [--limit N]

THE RULES: `www.zzzcg.me/robots.txt` withholds `/wp-admin/` only (2026-12-09); the list and its
pager are open, no `Crawl-delay`. The declared sitemap index carries 312 `oglas-sitemap*.xml`
files — the whole archive of ad pages, not a route.

THE PAGES: «Slobodna radna mjesta» (`/slobodna-radna-mjesta/`, canonical `/srm/`, WordPress and
Elementor) shows 36 cards `e-loop-item` a page. The next page is the one the page itself names
in `<div class="e-load-more-anchor" data-page="N" data-max-page="M" data-next-page="…">`; the
walk ends at `data-page == data-max-page` (the last page still names a page M+1, which does
not exist). Each card carries the ad number in its link (`/oglas/<number>/`), the title (`h3`),
three icon-list lines — the employer (building icon), a STREET ADDRESS (marker icon) and the
posting date `dd/mm/yyyy` (calendar icon) — and, in its classes, the municipality
(`opstina-<slug>`), the job category, the education level, the kind of employment and
`srm_tip-<slug>`.

THE RECORD: number, link, title and employer (scrubbed of contacts), municipality, category,
education level and kind as the site's own slugs, and `posted`. **The street address is never
emitted**; the ad page — which adds «Važi do», the salary, and the employer's telephone,
e-mail and address — is never opened.

THE WINDOW (#1858): every card is tagged `srm_tip-aktuelna` («current»), and page 244 of 244
was dated January 2026 on 2026-12-09: «current» is the site's label, the list is the year's
archive. Only ads at most `--max-age` days old (60 by default, the age counted in
Europe/Podgorica) are EMITTED; older ones read on the way are counted and never emitted. The
list is NOT reliably newest first — on 2026-12-09 page 23 held an ad of 23 November after one
of 13 November on an earlier page — so no page can be taken as the last inside the window: the
walk reads every page the list states (244, eight minutes at two seconds a page), and the window
is applied after. The pages that hold an ad posted after the oldest of an earlier page are
counted and printed.

THE PAGER'S HOLE (#1858, measured 2026-12-09): every ad of a day carries the same date, and the
pager does not order a day's ads the same way from one page to the next — page 2 repeated 30 of
page 1's 36 cards, on two requests out of two (deterministic, not a race). Each repeated card
fills a slot another ad could have held. The run counts the cards, the distinct ads and the
repeats; how many ads were never shown is NOT measured — at most the repeats, if the list's
stated total is exact — and the run says so; the page's filters are script calls, never
composed.

THE WITNESS: the pages walked against the `data-max-page` the list states, and the distinct ads
read, before the window.

Measured for #1858, 2026-12-09.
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

HOST = "www.zzzcg.me"
BASE = "https://www.zzzcg.me"
LIST = BASE + "/slobodna-radna-mjesta/"
NEXT = re.compile(r"https://www\.zzzcg\.me/srm/\?e-page-[0-9a-f]+=\d+")
MAX_PAGES = 300
MAX_AGE = 60
RETRY_WAIT = 10
sleep = time.sleep
today = lambda: local(datetime.datetime.now(datetime.timezone.utc))  # noqa: E731

def eu_summer(utc):
    """The EU summer-time rule (since 1996): from the last Sunday of March to the last Sunday of
    October, 01:00 UTC both. Computed here because Windows ships no tz database (`ZoneInfo`
    fails at import there, #1869's Windows jobs)."""
    def last_sunday(month):
        d = datetime.datetime(utc.year, month, 31, 1, tzinfo=datetime.timezone.utc)
        return d - datetime.timedelta(days=(d.weekday() + 1) % 7)
    return last_sunday(3) <= utc.astimezone(datetime.timezone.utc) < last_sunday(10)


def local(utc):
    """Europe/Podgorica's date: UTC+1, UTC+2 under the EU summer rule."""
    return (utc.astimezone(datetime.timezone.utc) + datetime.timedelta(hours=2 if eu_summer(utc) else 1)).date()
CARD = re.compile(r'class="elementor elementor-\d+ e-loop-item e-loop-item-(\d+) ([^"]*)"')
ANCHOR = re.compile(r'<div class="e-load-more-anchor" data-page="(\d+)" data-max-page="(\d+)" data-next-page="([^"]*)"')
LINK = re.compile(r'href="(https://www\.zzzcg\.me/oglas/(\d+)/)"')
TITLE = re.compile(r"<h3[^>]*>(.*?)</h3>", re.S)
LINE = re.compile(r'<svg aria-hidden="true" class="e-font-icon-svg (e-f[a-z]+-[a-z-]+)".*?</svg>\s*</span>\s*'
                  r'<span class="elementor-icon-list-text">(.*?)</span>', re.S)
EMPLOYER, ADDRESS, DATE = "e-fas-building", "e-fas-map-marker-alt", "e-far-calendar-alt"
POSTED = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
TAXA = {"opstina": "municipality", "kategorija_posla_nova": "category",
        "nivo_obrazovanja": "education", "vrsta_zaposlenja": "kind", "srm_tip": "srm_tip"}
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# ME: +382, mobile «06X XXX XXX», fixed «020 XXX XXX» — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[zzzcg] {msg}", file=sys.stderr)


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
    """The cards of a page: (post id, classes, block up to the next card)."""
    body = body or ""
    marks = list(CARD.finditer(body))
    return [(m.group(1), m.group(2), body[m.end():(marks[k + 1].start() if k + 1 < len(marks) else len(body))])
            for k, m in enumerate(marks)]


def record(pid, classes, block):
    link = LINK.search(block)
    if not link:
        return None
    lines = {}
    for icon, value in LINE.findall(block):
        lines.setdefault(icon, text(value))
    title, t1 = scrub(text(TITLE.search(block).group(1)) if TITLE.search(block) else None)
    employer, t2 = scrub(lines.get(EMPLOYER) or None)
    took = t1 + t2
    r = {"source": "zzzcg", "country": "ME", "ledger_id": f"zzzcg:{link.group(2)}", "id": link.group(2),
         "url": link.group(1), "title": title, "employer": employer}
    for c in classes.split():
        tax, _, slug = c.partition("-")
        if tax in TAXA and slug:
            r[TAXA[tax]] = slug
    m = POSTED.fullmatch(lines.get(DATE) or "")
    r["posted"] = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat() if m else None
    if took:
        r["withheld_fields"] = sorted(set(took))
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def age(r):
    return (today() - datetime.date.fromisoformat(r["posted"])).days if r.get("posted") else None


def cmd_list(a):
    rows, pages, failed, slots, repeats, inverted = {}, 0, [], 0, 0, 0
    last = min(a.pages, MAX_PAGES) if a.pages else MAX_PAGES
    url, stated, floor = LIST, None, None
    while url and pages < last:
        code, body = get(url)
        found = cards(body) if code == 200 else []
        if code == 200 and not found and pages == 0:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = cards(body) if code == 200 else []
        if code != 200 or not found:
            why = f"HTTP {code}" if code != 200 else "no card — the page changed shape"
            if pages == 0:
                die(f"{url}: {why} — the list is the run's spine.")
            failed.append(f"page {pages + 1}: {why}")
            break
        pages += 1
        anchor = ANCHOR.search(body)
        if anchor:
            stated = int(anchor.group(2))
        dates = []
        for pid, classes, block in found:
            r = record(pid, classes, block)
            if not r:
                continue
            slots += 1
            if r["id"] in rows:
                repeats += 1
                continue
            rows[r["id"]] = r
            if r["posted"]:
                dates.append(r["posted"])
        if dates:
            if floor is not None and max(dates) > floor:
                inverted += 1
            floor = min(dates) if floor is None else min(floor, min(dates))
        if not anchor or int(anchor.group(1)) >= int(anchor.group(2)):
            break
        nxt = html.unescape(anchor.group(3))
        url = nxt if NEXT.fullmatch(nxt) else None
        if not url:
            failed.append(f"page {pages}: the page names no next page of its own list ({nxt[:80]!r})")
    out = list(rows.values())
    kept = [r for r in out if r["posted"] is None or age(r) <= a.max_age]
    undated = sum(r["posted"] is None for r in out)
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    where = f"{pages} of the {stated} page(s) the list states" if stated else f"{pages} page(s); the list states no page count"
    if a.pages and stated and pages < stated:
        where = f"a SAMPLE: {where}"
    note(f"{where}: {slots} card(s), {len(out)} distinct ad(s) read"
         + (f" — **{repeats} card(s) repeated an ad of an earlier page: the pager orders same-day ads "
            f"differently from one page to the next; the ads it never showed are not measured, at most {repeats} "
            f"if its stated total is exact**"
            if repeats else "")
         + (f"; {inverted} page(s) held an ad posted after the oldest of an earlier page" if inverted else "")
         + f". **{len(kept)} emitted** (posted at most {a.max_age} day(s) ago"
         + (f", {undated} of them undated" if undated else "") + ")"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; older, counted and never emitted: {len(out) - len(kept)}" if len(out) > len(kept) else "")
         + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Zavod za zapošljavanje Crne Gore — the vacancy list, every page, inside an age window; no ad page, no street address.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page of the list (or its first N), filtered by age")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"emit only ads posted at most this many days ago (default {MAX_AGE})")
    s_.add_argument("--pages", type=int, help="a declared sample: the first N pages only")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
