#!/usr/bin/env python3
"""greenjobs.de (`www.greenjobs.de`, Germany): environmental jobs, the whole board on one page.

  greenjobs.py list [--max-age 60] [--full] [--limit N]

THE RULES (#2143): `robots.txt` has one group, `*`, which refuses `/_ads/`, `/a/` and some sorted lists.
Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE, three requests: `/angebote/index.html`, whose own link «alle N Angebote zeigen» gives the total
and the address of the whole list; that list, one card per advert; and the feed the list links (`?feed=atom`),
which gives each advert's day. The bare list shows only the latest ones. None of these addresses is composed.

ABOUT 180 LIVE ON ANOTHER HOST. `www.eejobs.de` is the sister site. Its adverts are cards of THIS list, with
title, employer, place and often a closing date: they are emitted from the card, `hosted_by` says
`www.eejobs.de`, and that host is never asked anything.

THE CARD gives the title, the employer, the place and, for about half, «Bewerbungsfrist: 11.01.2027». That date
decides. A card without one is judged by its day in the feed: at most `--max-age` days old, it is emitted with
`closes` null. An older one of this host is opened once, because its JobPosting can write a far `validThrough`
(an apprenticeship for next year). `2222-01-01` there, or `01.11.2099` on a card, means no end: read as no date. An older one on
eejobs.de cannot be checked: it is counted and named.

`--full` opens every advert of this host (about 490 requests): it adds the country and the `validThrough` of
adverts whose card has no date. Without an employer's date the site takes an advert down after six weeks
(its terms, § on deactivation), and that is what `validThrough` then says: `closes_from` is `advert`.

THE COUNTRY is written only on the advert's page. A few posts are in Uganda, Switzerland or the Netherlands,
so `country` is null for a row whose page was not read, or whose page says `XX` («weltweit»); `place` is the card's own words.

TWO SECTIONS: «Stellenangebote», and «Praktika, Azubistellen, Abschlussarbeiten etc.» (internships,
apprenticeships, theses, volunteer service). `section` carries the heading and the run counts them apart.

WHAT IS NEVER EMITTED: the advert's text, its contacts. `/gesuche/` (people looking for work) is never asked.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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

HOST = "www.greenjobs.de"
SISTER = "www.eejobs.de"
INDEX = f"https://{HOST}/angebote/index.html"
JOBS = "Stellenangebote"
NO_END = 2090                         # `2222-01-01` (the site) and `01.11.2099` (an employer) mean «no end»
BERLIN = datetime.timezone(datetime.timedelta(hours=1))     # in summer an advert stays one hour longer, never less

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "hosted_by", "title", "employer", "place", "section", "posted", "closes",
        "closes_from")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[greenjobs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST:
        die(f"{url}: not an address of {HOST}.", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def a_date(y, m, d):
    try:
        return datetime.date(int(y), int(m), int(d))
    except ValueError:
        return None


def real(d):
    return d if d and d.year < NO_END else None


def iso(s):
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)", s or "")
    return a_date(*m.groups()) if m else None


def the_list(index):
    """The whole list's address and the total, both from «alle N Angebote zeigen»."""
    m = re.search(r'<a href="([^"]+)">\s*alle ([\d.]+) Angebote zeigen', index)
    return (urllib.parse.urljoin(INDEX, htmlmod.unescape(m.group(1))), int(m.group(2).replace(".", ""))) if m else (None, None)


def cards(page):
    """Every card under its section's heading, in the page's order; one that does not read is None."""
    out, section = [], None
    for part in re.split(r'(?=<h2 id="|<div class="jobitem">)', page):
        if part.startswith("<h2 "):
            section = text(part[:part.find("</h2>")]) or None
        if not part.startswith("<div class=\"jobitem\">"):
            continue
        m = re.search(r'<strong><a href="([^"]+)"[^>]*>(.*?)</a></strong>(?:<svg.*?</svg>)?<br>(.*?)<br>', part, re.S)
        url = urllib.parse.urljoin(INDEX, htmlmod.unescape(m.group(1))) if m else ""
        i = re.search(r"--(\d+)/$|[?&]id=(\d+)(?:&|$)", url)
        host = urllib.parse.urlsplit(url).netloc
        if not i or host not in (HOST, SISTER):
            out.append(None)
            continue
        who, _, where = text(m.group(3)).rpartition("|")     # an employer can hold a «|»; the place comes last
        end = re.search(r"Bewerbungsfrist:\s*(\d{1,2})\.(\d{1,2})\.(\d{4})", part)
        out.append({"id": i.group(1) or i.group(2), "url": url, "host": host, "title": text(m.group(2)) or None,
                    "employer": who.strip() or None, "place": where.strip() or None, "section": section,
                    "closes": real(a_date(*reversed(end.groups()))) if end else None})
    return out


def days(feed):
    """id -> the day the feed gives it."""
    out = {}
    for e in re.findall(r"<entry>.*?</entry>", feed, re.S):
        i, d = re.search(r"<id>[^<]*[?&](?:amp;)?id=(\d+)", e), re.search(r"<updated>([^<]+)", e)
        if i and d and iso(d.group(1)):
            out[i.group(1)] = iso(d.group(1))
    return out


def advert(page):
    """The JobPosting's country and dates; None when the page has none."""
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            j = json.loads(block, strict=False)
        except ValueError:
            continue
        if isinstance(j, dict) and j.get("@type") == "JobPosting":
            where = (j.get("jobLocation") or {}).get("address") or {}
            land = where.get("addressCountry")
            return {"country": land if land and land != "XX" else None, "posted": iso(j.get("datePosted")),
                    "closes": real(iso(j.get("validThrough")))}
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(BERLIN).date()
    code, index = get(INDEX)
    url, stated = the_list(index) if code == 200 else (None, None)
    if not url:
        die(f"{INDEX}: HTTP {code}, no «alle N Angebote zeigen» — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    code, page = get(url)
    found = cards(page) if code == 200 else []
    if not found:
        die(f"{url}: HTTP {code}, no card, {stated} stated — a misreading, not an empty board.", EXIT_PARTIAL)
    link = re.search(r'href="(\?feed=atom)"', page)
    code, feed = get(urllib.parse.urljoin(url, link.group(1))) if link else (None, "")
    posted = days(feed) if code == 200 else {}
    if not posted:
        note(f"the feed gave no day (HTTP {code}): a card without a closing date cannot be judged from the list")
    missed = sum(c is None for c in found)
    todo = list({c["id"]: c for c in found if c}.values())
    repeated = len(found) - missed - len(todo)
    emitted = sister = other = closed = old = opened = undated = held = lost = 0
    unread, named, no_day = [], [], []
    for c in todo:
        if a.limit and emitted >= a.limit:
            held += 1
            continue
        day, closes, src, country = posted.get(c["id"]), c["closes"], "card" if c["closes"] else None, None
        stale = day is None or (today - day).days > a.max_age
        if c["host"] == HOST and (a.full or (closes is None and stale)):
            code, body = get(c["url"])
            opened += 1
            j = advert(body) if code == 200 else None
            if j is None:
                unread.append(c["url"])
                note(f"{c['url']}: HTTP {code}, no JobPosting — not read, named here")
                if closes is None and stale:
                    lost += 1
                    continue
            else:
                country, day = j["country"], day or j["posted"]
                if closes is None and j["closes"]:
                    closes, src = j["closes"], "advert"
                stale = day is None or (today - day).days > a.max_age
        if closes and closes < today:
            closed += 1
            continue
        if closes is None and day is None:
            no_day.append(c["url"])
            continue
        if closes is None and stale:
            old += 1
            if c["host"] == SISTER:
                named.append(c["id"])
            continue
        rec = {"source": "greenjobs", "country": country, "ledger_id": f"greenjobs:{c['id']}", "id": c["id"], "url": c["url"],
               "hosted_by": c["host"], "title": c["title"], "employer": c["employer"], "place": c["place"], "section": c["section"],
               "posted": day.isoformat() if day else None, "closes": closes.isoformat() if closes else None, "closes_from": src}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
        sister += c["host"] == SISTER
        other += c["section"] != JOBS
        undated += closes is None
    note(f"{stated} adverts stated, {len(found)} card(s) read ({len(posted)} dated by the feed): **{emitted} emitted** + {closed} closed "
         f"+ {old} older than {a.max_age} days with no closing date + {lost} unread + {len(no_day)} with no day at all + {repeated} repeated "
         f"+ {missed} that do not read" + (f" + {held} not reached (--limit)" if held else "") + f". Of the emitted, {emitted - other} job(s) "
         f"and {other} internship(s), apprenticeship(s) or volunteer post(s); {sister} on {SISTER}, from their card alone; {undated} "
         f"write no closing date. {opened} advert(s) opened, {len(unread)} of them unread.")
    if named:
        note(f"set aside on {SISTER}, too old to keep without a closing date: {', '.join(named)}")
    if no_day:
        note(f"no day and no closing date, set aside: {', '.join(no_day)}")
    if len(found) != stated:
        note(f"{stated} stated against {len(found)} read: the list moved between two requests, or a card is written another way")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or no_day or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="greenjobs.de: the whole list, dated by its own feed, one row per open advert.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the whole list in three requests, plus the old undated adverts (about 70), 2 s apart")
    s_.add_argument("--max-age", type=int, default=60, help="keep an advert with no closing date at most this many days (60)")
    s_.add_argument("--full", action="store_true", help="open every advert of this host (about 490 requests): country, validThrough")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
