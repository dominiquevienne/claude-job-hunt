#!/usr/bin/env python3
"""Career Point Kenya (`www.careerpointkenya.co.ke`, Kenya): the newest post sitemap, then each advert (#2211).

  careerpointkenya.py list [--max-age DAYS]

WHY NOT THE LIST: `/jobs/` states 29 087 results and its page 2 serves page 1 again over plain HTTP, so only
10 adverts are reachable there. The sitemaps declared by `robots.txt` hold every post with its date in the
address, `/2026/12/03/<slug>/`. The run reads the newest one, and the one before while it still holds recent
posts. The 29 087 is an archive since 2011: 15 posts were younger than 60 days on 2026-12-10.

A POST IS NOT ALWAYS AN ADVERT: career articles share the sitemaps. An advert carries a job category
(«Audit Jobs In Kenya») and «Job» in its title; the others are counted.

THE CLOSING DATE is in the text when there is one («to [address] by 23rd November 2026»), see `_closing.py`;
without one, `--max-age` decides. NO EMPLOYER FIELD: the name ends the title («Audit Assistant Job SportPesa»).
It is emitted as `employer_in_title` and never as `employer`. NOT ONLY KENYA: adverts for Rwanda and Tanzania
sit in «Jobs In Kenya»; `country` is KE unless the address or the «Location:» line names another country.
No terms page is linked; the text is not emitted, only its length.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

from _closing import closing
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, scrub

S = Site("careerpointkenya", "www.careerpointkenya.co.ke", "en")
INDEX = f"https://{S.host}/sitemap_index.xml"
CHILD = re.compile(r"^https://www\.careerpointkenya\.co\.ke/post-sitemap(\d*)\.xml$")
POST = re.compile(r"^https://www\.careerpointkenya\.co\.ke/(\d{4})/(\d{2})/(\d{2})/([^/]+)/$")
NEIGHBOURS = {"rwanda": "RW", "tanzania": "TZ", "uganda": "UG", "ethiopia": "ET", "somalia": "SO", "south sudan": "SS",
              "burundi": "BI", "zambia": "ZM", "malawi": "MW", "nigeria": "NG", "ghana": "GH"}

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def country_of(slug, location):
    """KE, unless the last word of the address or the «Location:» line names another country."""
    for name, iso in NEIGHBOURS.items():
        if slug.endswith("-" + name.replace(" ", "-")) or re.search(rf"\b{name}\b", (location or "").lower()):
            return iso
    return "KE"


def read_post(url, page):
    """(kind, record): «advert» with its record, «article» without one, (None, None) when the page did not read."""
    m, pid = POST.match(url), re.search(r"\bpostid-(\d+)\b", page)
    h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", page)
    body = re.search(r'(?s)<div class="entry-content[^"]*single-content"[^>]*>(.*)', page)
    if not m or not pid or not h1 or not body:
        return None, None
    title, text = flat(h1.group(1)), flat(body.group(1))
    cats = [flat(x) for x in re.findall(r'(?s)href="https://www\.careerpointkenya\.co\.ke/category/[^"]+" rel="tag">(.*?)</a>', page)]
    if not re.search(r"(?i)\bjobs?\b", title) or not any(re.search(r"(?i)\bjobs?\b", c) for c in cats):
        return "article", None
    own = text.split("Categories:")[0]
    place = re.search(r"\bLocation\s*:\s*(.{2,60}?)(?=\s+(?:Description|Summary|Purpose|Role|Type|Job|Report|Department|Duration|Salary)\b|[.;|]|$)", own)
    place = scrub(place.group(1).strip(" ,-")) if place else None
    closes, written = closing(own)
    tail = re.search(r"(?i)\bjob\s+(\S.*)$", title)
    return "advert", declare({
        "source": "careerpointkenya", "country": country_of(m.group(4), place), "ledger_id": f"careerpointkenya:{pid.group(1)}",
        "id": pid.group(1), "url": url, "title": scrub(title), "employer": None,
        "employer_in_title": scrub(tail.group(1)) if tail else None, "location": place, "categories": [scrub(c) for c in cats],
        "posted": f"{m.group(1)}-{m.group(2)}-{m.group(3)}", "closes": closes.isoformat() if closes else None,
        "closes_as_written": scrub(written), "description_chars": len(own),
    }, contacts_in(own))


def cmd_list(a, get=None, today=None):
    get, today = get or S.get, today or today_utc()
    cut = today - datetime.timedelta(days=a.max_age) if a.max_age else None
    code, xml = get(INDEX)
    kids = sorted(((int(m.group(1) or 1), u) for u, _ in (entries(xml) if code == 200 else ()) for m in [CHILD.match(u)] if m), reverse=True)
    if not kids:
        S.die(f"{INDEX}: HTTP {code}, no post sitemap — it did not read; this is not an empty board.", EXIT_PARTIAL)
    todo, unread, files, total = {}, [], 0, 0
    for _n, url in kids:
        code, xml = get(url)
        files += 1
        dated = [(datetime.date(*map(int, m.groups()[:3])), u) for u, _ in (entries(xml) if code == 200 else ()) for m in [POST.match(u)] if m]
        if not dated:
            S.die(f"{url}: HTTP {code}, no dated post — the sitemap did not read.", EXIT_PARTIAL)
        total += len(dated)
        new = [x for x in dated if cut is None or x[0] >= cut]
        todo.update({u: d for d, u in new})
        # the files are in date order: one that still holds an older post is the last one needed
        if len(new) < len(dated) or cut is None:
            break
    keep, emitted, gone, articles = Open(today, max_age=a.max_age), 0, 0, 0
    for url in sorted(todo, key=lambda u: (todo[u], u), reverse=True):
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        kind, r = read_post(url, page) if code == 200 else (None, None)
        if kind is None:
            unread.append(url)
            S.note(f"{url}: HTTP {code} — not read, named here")
        elif kind == "article":
            articles += 1
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{files} of {len(kids)} post sitemap(s) read, {total} post(s), {len(todo)} of the last {a.max_age or 'all'} days opened: "
           f"**{emitted} emitted**, {articles} article(s) set aside, {gone} gone, {len(unread)} not read.")
    S.note(keep.said())
    if unread:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Career Point Kenya: the newest post sitemap, then each recent advert.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the adverts of the last --max-age days, each opened once")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
