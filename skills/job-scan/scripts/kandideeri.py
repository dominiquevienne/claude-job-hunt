#!/usr/bin/env python3
"""Kandideeri.ee (`www.kandideeri.ee`, Estonia): a general board, with adverts in Estonia and abroad. One advert is one
row, each opened once.

  kandideeri.py list [--max-age DAYS] [--limit N]

THE RULES (#2279): `robots.txt` allows `/jobs/` and `/job/`, and refuses every filter and the list's own pager
(`/jobs/?`, `page=`). Neither is ever asked. Every URL is guarded with `agents=("claude-user",)`; 2 s between requests.

THE ROUTE IS TWO PAGES THAT COMPLETE EACH OTHER: the declared sitemap, and the first page of `/jobs/`. The sitemap is
behind by the newest adverts: on 2026-12-10 it held 89, and 17 of the 20 on the list were not in it. 89 + 17 = 106,
the total the list states. That total is the witness. The day more than 20 new adverts wait for the sitemap, the run
falls short of it and says by how many.

THE DATE DECIDES: `validThrough`, often empty. An advert past it is counted, never emitted; one without it is kept
when it was posted at most `--max-age` days ago (60, strict).

THE COUNTRY is the advert's own: the site writes it in English. One the table does not know is null, with
`country_as_written`.

WHAT IS NEVER EMITTED: the advert's text, the contact it can hold, the street. CVs and accounts are never asked.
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

HOST = "www.kandideeri.ee"
LIST, SITEMAP = f"https://{HOST}/jobs/", f"https://{HOST}/sitemap.xml"
ADVERT = re.compile(r"https://www\.kandideeri\.ee/job/(\d+)/[^\"<?#\s]*")
TOTAL = re.compile(r"(\d+)\s+töökohta")
COUNTRIES = {"estonia": "EE", "finland": "FI", "latvia": "LV", "lithuania": "LT", "sweden": "SE", "norway": "NO", "denmark": "DK", "germany": "DE",
             "netherlands": "NL", "belgium": "BE", "austria": "AT", "switzerland": "CH", "poland": "PL", "france": "FR", "spain": "ES", "iceland": "IS",
             "ireland": "IE", "united kingdom": "GB"}
MAX_AGE = 60
TALLINN = datetime.timezone(datetime.timedelta(hours=2))      # winter time: in summer the day turns one hour late
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = phone(r"(?:(?:\+|00)372[\s-]?)?[3-9]\d{2}[\s-]?\d{4}|(?:(?:\+|00)372[\s-]?)?5\d{3}[\s-]?\d{4}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "country_as_written", "ledger_id", "id", "url", "title", "employer", "place", "region", "postal_code",
        "field", "employment", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kandideeri] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not a page of {HOST}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "et-EE,et;q=0.9"})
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
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
    return PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s)) or None


def day(v):
    try:
        return datetime.date.fromisoformat(str(v or "")[:10])
    except ValueError:
        return None


def record(number, url, page):
    """The advert of the page; None when it holds no posting with this number."""
    for p in postings(page):
        its = ADVERT.match(str(p.get("url") or ""))
        if not its or its[1] != number or not text(label(p.get("title"))):
            continue
        a = one(one(p.get("jobLocation")).get("address"))
        land = text(label(a.get("addressCountry")))
        kinds = p.get("employmentType")
        posted, closes = day(p.get("datePosted")), day(p.get("validThrough"))
        return {"source": "kandideeri", "country": COUNTRIES.get((land or "").lower()), "country_as_written": land, "ledger_id": f"kandideeri:{number}",
                "id": number, "url": url, "title": text(label(p.get("title"))), "employer": text(label(p.get("hiringOrganization"))),
                "place": text(label(a.get("addressLocality"))), "region": text(label(a.get("addressRegion"))),
                "postal_code": text(label(a.get("postalCode"))), "field": text(label(p.get("industry"))),
                "employment": [k for k in (kinds if isinstance(kinds, list) else [kinds]) if k] or None,
                "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None}
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(TALLINN).date()
    code_list, page = get(LIST)
    newest = {m[1]: m[0] for m in ADVERT.finditer(page)} if code_list == 200 else {}
    code_map, body = get(SITEMAP)
    mapped = {m[1]: m[0] for m in ADVERT.finditer(body)} if code_map == 200 else {}
    if not newest or not mapped:
        die(f"{LIST}: HTTP {code_list}, {len(newest)} advert(s); {SITEMAP}: HTTP {code_map}, {len(mapped)} — a misreading, not an empty board.", EXIT_PARTIAL)
    stated = TOTAL.search(page)
    total = int(stated[1]) if stated else None
    adverts = {**newest, **mapped}
    n, unread = collections.Counter(), []
    for number, url in adverts.items():
        if a.limit and n["emitted"] >= a.limit:
            break
        code, page = get(url)
        n["opened"] += 1
        rec = record(number, url, page) if code == 200 else None
        if rec is None:
            unread.append(url)
            note(f"{url}: HTTP {code}, no posting with this number — not read, named here")
        elif rec["closes"] and rec["closes"] < today.isoformat():
            n["past"] += 1
        elif not rec["closes"] and not (rec["posted"] and (today - day(rec["posted"])).days <= a.max_age):
            n["old"] += 1
        else:
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False))
            n["emitted"] += 1
            n["undated"] += not rec["closes"]
            n["abroad"] += rec["country"] != "EE"
    left = len(adverts) - n["opened"]
    note(f"the site states {total if total is not None else 'no total'}; {len(mapped)} advert(s) in the sitemap and {len(set(newest) - set(mapped))} more on the "
         f"first list page: {len(adverts)}, of which {n['opened']} opened" + (f" and {left} not (--limit)" if left else "")
         + f". **{n['emitted']} emitted ({n['undated']} without a closing date, {n['abroad']} not in Estonia) + {n['past']} past the closing date + {n['old']} "
         f"without one and older than {a.max_age} days + {len(unread)} unread = {n['opened']} opened.**"
         + (f" {total - len(adverts)} of the stated total are not reached." if total and total > len(adverts) else ""))
    if unread or total is None or total > len(adverts):
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="Kandideeri.ee (Estonia): every advert of the sitemap and of the first list page, each opened once.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every advert, each opened (106 on 2026-12-10, about four minutes)")
    s_.add_argument("--max-age", type=positive, default=MAX_AGE, help="days, for an advert without a closing date (60 by default)")
    s_.add_argument("--limit", type=positive, help="stop after N adverts emitted")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
