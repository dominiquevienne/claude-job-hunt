#!/usr/bin/env python3
"""Störf.is (`www.storf.is`, Iceland): an aggregator of Icelandic vacancies, read from the data its
served pages carry: the front page, then each category and region page its sitemap declares.

  storf_is.py list [--limit N] [--max-age 60]

THE RULES (#2042): `robots.txt` names Claude-User with `Allow: /`, and `*` is `Allow: /` too. Every
URL is guarded with `agents=("claude-user",)`, and `gate()` then refuses every path but `/`,
`/sitemap.xml`, `/flokkur/<category>` and `/landssvaedi/<region>`.

THE ROUTE

The pages are server-rendered Next.js, and their own `self.__next_f.push(…)` scripts carry the
adverts as objects. The front page holds the 24 newest and the promoted ones, with the total of each
list (313 + 2 on 2026-12-10, the «315 laus störf» the page shows). **A category page
`/flokkur/<category>` holds the whole category** (62 in `kennsla`), so the 29 the sitemap declares
reach the rest. An advert is in several categories and is emitted once. The run line prints the
distinct adverts read next to the total of the front page. No data address is asked, no advert page is
opened, and `/go/<slug>` (the site's frame around another host's page) is never followed.

THE RECORD

`url` is the advert at its source, as the site links it; for an advert posted on Störf.is itself, its
`/starf/<slug>` page. `aggregated_from` is the source's host, None when the advert is the site's own.
`same_as` is set only where that link IS the id in a board this plugin has a card for:
`island-is:<id>` (island.is, Starfatorg and the Directorate of Labour) and `hagvangur:<slug>`.
Nothing is de-duplicated. `country` is `IS` when every region the advert names is Icelandic, else
None, counted. An advert past its deadline is counted, never emitted; one without a deadline is kept
for `--max-age` days from its creation.

Never emitted: the description and other free text (they name people), and `applyEmail`, declared in
`withheld_fields`. 2 s between requests.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.storf.is"
BASE = f"https://{HOST}"
PATHS = re.compile(r"/|/sitemap\.xml|/(?:flokkur|landssvaedi)/[a-z0-9_]+")
CATEGORY = re.compile(r"<loc>\s*(?:https://www\.storf\.is)?(/(?:flokkur|landssvaedi)/[a-z0-9_]+)\s*</loc>")
PUSH = re.compile(r'self\.__next_f\.push\((\[1,".*?"\])\)</script>', re.S)
SAME_AS = ((re.compile(r"https://island\.is/starfatorg/(x-[0-9a-f-]{36})/?$"), "island-is"),
           (re.compile(r"https://island\.is/s/vinnumalastofnun/laus-storf/([^/?#]+)/?$"), "island-is"),
           (re.compile(r"https://www\.hagvangur\.is/jobs/([^/?#]+)/?$"), "hagvangur"))
REGIONS = {"höfuðborgarsvæðið", "höfuðborgarsvæði", "reykjanes", "suðurnes", "vesturland", "vestfirðir", "norðurland",
           "norðurland eystra", "norðurland vestra", "austurland", "suðurland", "allt landið", "landið allt"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "area", "categories", "posted", "closes",
        "aggregated_from", "same_as", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[storf_is] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST or parts.query or not PATHS.fullmatch(parts.path):
        die(f"{url}: not one of the pages this tool reads — never sent", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """`(code, text)`; code 0 when the transport itself failed, so the walk names the page and goes on."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "is,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(v):
    """Plain text without the soft hyphens the source puts inside names («Heilbrigð\\xadis\\xadstofnun»)."""
    if not isinstance(v, str) or v.startswith("$"):
        return None
    return re.sub(r"\s+", " ", htmlmod.unescape(v).replace("\xad", "")).strip() or None


def stream(page):
    out = []
    for raw in PUSH.findall(page):
        try:
            out.append(json.loads(raw)[1])
        except ValueError:
            continue
    return "".join(out)


def after(st, key):
    """The JSON value written after `"key":` in the page's own data, or None."""
    i = st.find(f'"{key}":')
    if i < 0:
        return None
    try:
        return json.JSONDecoder().raw_decode(st, i + len(key) + 3)[0]
    except ValueError:
        return None


def home_lists(page):
    """`(adverts, total)` of the front page: the promoted list and the newest, each with its own total."""
    st, ads, total = stream(page), [], 0
    for key in ("initialBoostedListings", "initialListings"):
        o = after(st, key)
        if not isinstance(o, dict) or not isinstance(o.get("items"), list) or not isinstance(o.get("total"), int):
            return [], None
        ads += o["items"]
        total += o["total"]
    return ads, total


def category_list(page):
    """The adverts of a category page, or None when the page carries no such list."""
    pages = after(stream(page), "pages")
    if not isinstance(pages, list) or not all(isinstance(p, list) for p in pages):
        return None
    return [a for p in pages for a in p]


def day(v):
    m = re.match(r"\d{4}-\d{2}-\d{2}", v) if isinstance(v, str) else None
    try:
        return datetime.date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def country(area):
    parts = [p.strip().lower() for p in (area or "").split(",") if p.strip()]
    return "IS" if parts and all(p in REGIONS for p in parts) else None


def record(ad):
    ident, slug = str(ad["id"]), text(ad.get("seoUrl"))
    link = next((x for x in (text(ad.get("url")), text(ad.get("applyUrl"))) if x and re.match(r"https?://", x)), None)
    posted, closes, area = day(ad.get("createdAt")), day(ad.get("expires")), text(ad.get("area"))
    rec = {"source": "storf_is", "country": country(area), "ledger_id": f"storf_is:{ident}", "id": ident,
           "url": link or (f"{BASE}/starf/{urllib.parse.quote(slug)}" if slug else None), "title": text(ad.get("title")),
           "employer": text((ad.get("company") or {}).get("name")), "place": text(ad.get("town")), "area": area,
           "categories": [c for c in (text(x.get("name")) for x in ad.get("categories") or []) if c] or None,
           "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
           "aggregated_from": urllib.parse.urlsplit(link).netloc.lower() if link else None}
    for rx, board in SAME_AS:
        m = rx.match(link or "")
        if m:
            rec["same_as"] = f"{board}:{m.group(1)}"
    if ad.get("applyEmail"):
        rec["withheld_fields"], rec["contacts_withheld"] = ["application_email"], True
    return rec


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    cut = today - datetime.timedelta(days=a.max_age)
    code, page = get(BASE + "/")
    first, total = home_lists(page) if code == 200 else ([], None)
    if not first:
        die(f"{BASE}/: HTTP {code}, no advert in the page's data — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    code, sitemap = get(BASE + "/sitemap.xml")
    cats = list(dict.fromkeys(CATEGORY.findall(sitemap))) if code == 200 else []
    unread = []
    if not cats:
        unread.append("/sitemap.xml")
        note(f"{BASE}/sitemap.xml: HTTP {code}, no category or region — only the front page is read")
    seen, same, froms = set(), collections.Counter(), collections.Counter()
    n = dict.fromkeys(("emitted", "closed", "old", "undated", "nocountry", "broken", "repeats", "own"), 0)
    pages, stop = 1, None

    def take(ads):
        nonlocal stop
        for ad in ads:
            if stop:
                return
            if not isinstance(ad, dict) or not ad.get("id") or not text(ad.get("title")):
                n["broken"] += 1
                continue
            rec = record(ad)
            if rec["id"] in seen:
                n["repeats"] += 1
                continue
            seen.add(rec["id"])
            if not rec["url"]:
                n["broken"] += 1
            elif rec["closes"] and rec["closes"] < today.isoformat():
                n["closed"] += 1
            elif not rec["closes"] and rec["posted"] and rec["posted"] < cut.isoformat():
                n["old"] += 1
            else:
                print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
                n["emitted"] += 1
                n["undated"] += not rec["closes"]
                n["nocountry"] += rec["country"] is None
                n["own"] += rec["aggregated_from"] is None
                froms[rec["aggregated_from"]] += rec["aggregated_from"] is not None
                if "same_as" in rec:
                    same[rec["same_as"].split(":")[0]] += 1
                if a.limit and n["emitted"] >= a.limit:
                    stop = f"stopped by --limit {a.limit}"

    take(first)
    for path in cats:
        if stop:
            break
        code, page = get(BASE + path)
        ads = category_list(page) if code == 200 else None
        if ads is None:
            unread.append(path)
            note(f"{path}: HTTP {code}, no list in the page's data — not read, named here")
            if code in (401, 403, 429):
                stop = f"stopped: the host answered HTTP {code}, the rest was not asked"
            continue
        pages += 1
        take(ads)
    gap = total - len(seen)
    note(f"**{n['emitted']} emitted** over {pages} page(s) ({len(cats)} category and region pages in the sitemap), from {len(seen)} distinct advert(s) "
         f"read; the site states {total}" + (f", {gap} more than read" if gap > 0 else f", {-gap} fewer than read" if gap else "")
         + f". Set aside: {n['closed']} closed by their own deadline, {n['old']} without a deadline and created before {cut.isoformat()} "
         f"({a.max_age} days), {n['broken']} without id, title or address. {n['repeats']} repeat(s) met again; {n['undated']} emitted without "
         f"a deadline, {n['nocountry']} without an established country. Sources: {n['own']} the site's own, "
         + ", ".join(f"{h} {c}" for h, c in froms.most_common(8)) + f"{f', {len(froms) - 8} other host(s)' if len(froms) > 8 else ''}; same_as by the advert's own "
         f"link: {', '.join(f'{b} {c}' for b, c in sorted(same.items())) or 'none'}; no uncertain match is looked for. "
         f"{len(unread)} page(s) unread." + (f" {stop}." if stop else ""))
    if unread or n["broken"] or (gap > 0 and not stop):
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Störf.is (Iceland): the front page and every category and region page of its sitemap.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the front page, then each category and region")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    s_.add_argument("--max-age", type=int, default=60, help="days since creation, for an advert without a deadline (default 60)")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
