#!/usr/bin/env python3
"""ResearchJobs.cz (`www.researchjobs.cz`, Czechia): a research and university board, read from its declared
sitemap, each advert opened once for its `JobPosting`. One advert = one row.

  researchjobs_cz.py list [--max-adverts N] [--max-age DAYS] [--limit N]

THE RULES (#2124): `robots.txt` refuses ClaudeBot and names no Claude-User, which falls under `*`:
`Crawl-delay: 5`, and `/jm-ajax/`, `/wp-admin/admin-ajax.php`, `/listings/` and `?share=` refused. None of them
is asked. Every URL is guarded with `agents=("claude-user",)`, and requests are 5 s apart.

THE ROUTE: the list page is filled by the refused AJAX call and holds 4 adverts in its HTML. `sitemap.xml`, which
`robots.txt` declares, names `sitemap-1.xml`, which named 234 `/job/<slug>/` addresses on 2026-12-10 among the
site's pages: a full walk is about 20 minutes and is the default. Doctoral theses (`/dizertacni-prace/`) and the
foreign offers are lists of their own on the site, and are not asked.

THE DATE DECIDES: an advert past `validThrough` is counted, never emitted. One that writes none is kept when its
`datePosted` is at most `--max-age` days old (60, strict); the others are counted. The sitemap keeps adverts of
2016 and 2020, so its own count is not a count of open posts.

WHAT IS NOT AN ORDINARY POST IS COUNTED APART. `kind` is `doctoral` or `internship` when the board files the advert
under that type («Dizertace», «Stáž») or when its title says it («PhD position», «stážista», never «postdoktorand»),
else `post`. All three are emitted under their kind, and the run line counts each. The type matters: half of the
adverts filed as theses or internships have a title that reads like an ordinary post.

AN ADVERT IS TIED TO ITS PAGE BY ITS TITLE, which must be the page's heading, and its id is the page's article number.
The posting's `identifier` is not used: a copied advert keeps the address of the one it was copied from.

The same vacancy can be published twice, in Czech and in English, under two ids: two adverts, two rows.

WHAT IS NEVER EMITTED: the description (it names people and their addresses), the employer's links.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _site import declare
from _ua import UA
from _withheld import phone
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.researchjobs.cz"
INDEX = f"https://{HOST}/sitemap.xml"
PART = re.compile(r"https://www\.researchjobs\.cz/sitemap-\d+\.xml")       # never `image-sitemap-1.xml`
ADVERT = re.compile(r"https://www\.researchjobs\.cz/job/[^/?#]+/")
KINDS = (("doctoral", "dizertace", re.compile(r"(?i)\bph\.?\s?-?d\b|\bdoktorand|\bdoctoral")),
         ("internship", "staz", re.compile(r"(?i)\bstáž|\bintern(?:ship)?s?\b")))
REGIONS = {"Hlavní město Praha", "Středočeský kraj", "Jihočeský kraj", "Plzeňský kraj", "Karlovarský kraj", "Ústecký kraj", "Liberecký kraj",
           "Královéhradecký kraj", "Pardubický kraj", "Kraj Vysočina", "Jihomoravský kraj", "Olomoucký kraj", "Zlínský kraj",
           "Moravskoslezský kraj"}              # the fourteen regions of Czechia, as the board writes them
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)420[\s-]?)?[2-7]\d{2}[\s-]?\d{3}[\s-]?\d{3}")
CET = datetime.timezone(datetime.timedelta(hours=1))       # the board's day, an hour behind in summer

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "region", "fields", "employment_as_shown", "kind", "posted",
        "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[researchjobs-cz] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "cs-CZ,cs;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    """What a reader sees: tags out, entities undone, spaces folded, an address or a number withheld."""
    s = htmlmod.unescape(htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or "")))      # the posting escapes its titles twice
    s = re.sub(r"\s+", " ", s).strip()
    return PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s)) or None


def day(v):
    try:
        return datetime.date.fromisoformat(str(v or "")[:10])
    except ValueError:
        return None


def kind(title, types):
    """The board's own type first, then the title."""
    return next((k for k, slug, rx in KINDS if slug in types or rx.search(title)), "post")


def locs(xml):
    return [htmlmod.unescape(u) for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", xml, re.S)]


def record(page, url):
    """The advert's own posting: the one whose title is the page's own heading. Its `identifier` is not asked: a copied
    advert keeps the address of the one it was copied from. The id is the page's own article number."""
    art = re.search(r'<article id="post-(\d+)" class="([^"]*)"', page)
    head = re.search(r'<h1 class="page-title">(.*?)</h1>\s*<h2 class="page-subtitle">(.*?)</h2>', page, re.S)
    for p in postings(page) if art and head else ():
        title = text(label(p.get("title")))
        if not title or title != text(head.group(1)):
            continue
        place = one(p.get("jobLocation")).get("address")
        region = text(place if isinstance(place, str) else label(one(place).get("addressRegion")))
        types = re.findall(r'<li class="job-type[^"]*">(.*?)</li>', head.group(2), re.S)
        box = re.search(r'<div class="job_listing-categories">(.*?)</div>', page, re.S)
        return {"source": "researchjobs", "country": text(label(one(place).get("addressCountry"))) or ("CZ" if region in REGIONS else None),
                "ledger_id": f"researchjobs:{art.group(1)}", "id": art.group(1), "url": url, "title": title,
                "employer": text(label(p.get("hiringOrganization"))), "region": region,
                "fields": [text(c) for c in re.findall(r"<a [^>]*>(.*?)</a>", box.group(1), re.S)] or None if box else None,
                "employment_as_shown": ", ".join(filter(None, map(text, types))) or None,
                "kind": kind(title, re.findall(r"\bjob_listing_type-([\w-]+)", art.group(2))),
                "posted": day(p.get("datePosted")), "closes": day(p.get("validThrough"))}
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(CET).date()
    code, xml = get(INDEX)
    parts = [u for u in locs(xml) if PART.fullmatch(u)] if code == 200 else []
    if not parts:
        die(f"{INDEX}: HTTP {code}, no page sitemap — a misreading, not an empty board.", EXIT_PARTIAL)
    urls, unread = [], []
    for part in parts:
        code, xml = get(part)
        found = locs(xml) if code == 200 else []
        if not found:
            unread.append(part)
            note(f"{part}: HTTP {code}, no address — not read, named here")
        urls += [u for u in found if ADVERT.fullmatch(u)]
    urls = list(dict.fromkeys(urls))
    if not urls:
        die("the sitemap names no advert — a misreading, not an empty board.", EXIT_PARTIAL)
    n, kinds, seen = collections.Counter(), collections.Counter(), set()
    for url in urls[:a.max_adverts]:
        if a.limit and n["emitted"] >= a.limit:
            break
        code, page = get(url)
        n["opened"] += 1
        if code in (404, 410):
            n["gone"] += 1
            continue
        rec = record(page, url) if code == 200 else None
        if not rec or not rec["title"]:
            unread.append(url)
            note(f"{url}: HTTP {code}, no posting of its own — not read, named here")
            continue
        if rec["id"] in seen:
            n["again"] += 1
            continue
        seen.add(rec["id"])
        if rec["closes"]:
            if rec["closes"] < today:
                n["expired"] += 1
                continue
        elif not rec["posted"]:
            n["undated"] += 1
            continue
        elif (today - rec["posted"]).days > a.max_age:
            n["old"] += 1
            continue
        kinds[rec["kind"]] += 1
        n["no_close"] += rec["closes"] is None
        for k in ("posted", "closes"):
            rec[k] = rec[k].isoformat() if rec[k] else None
        print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
        n["emitted"] += 1
    left = len(urls) - n["opened"]
    note(f"the sitemap names {len(urls)} advert(s), closed ones included: {n['opened']} opened"
         + (f", **{left} not opened (--max-adverts/--limit)**" if left else "") + f". **{n['emitted']} emitted**, by kind "
         f"{dict(kinds.most_common())}, {n['no_close']} without a closing date · set aside: {n['expired']} past their closing date, {n['old']} "
         f"without one and older than {a.max_age} days, {n['undated']} without any date, {n['again']} shown twice, "
         f"{n['gone']} gone (404/410), {len(unread)} unread.")
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ResearchJobs.cz: the adverts of the declared sitemap, each opened once, 5 s apart.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert of the sitemap (234 on 2026-12-10, about 20 minutes)")
    s_.add_argument("--max-adverts", type=int, help="open at most this many")
    s_.add_argument("--max-age", type=int, default=60, help="days an advert without a closing date stays (default 60)")
    s_.add_argument("--limit", type=int, help="stop after this many rows")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
