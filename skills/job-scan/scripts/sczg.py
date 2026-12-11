#!/usr/bin/env python3
"""Student servis, Sveučilište u Zagrebu (`www.sczg.unizg.hr`, Croatia): the student jobs of the University of
Zagreb's student centre, from the public list its own page names.

  sczg.py list [--category «Trgovina; Prodaja»] [--word WORD]
  sczg.py categories

THE RULES (#2249): the host has no `robots.txt` (404), which is a certain absence of rules. Every URL is still
guarded, with `agents=("claude-user",)`.

THE ROUTE. The page `/poslovi` carries its first 30 adverts as data, and each of them names the list it comes
from: `/wp-json/wp/v2/jobs`, WordPress's public list, open to all with no key and no header. It is asked for
100 adverts at a time with `_fields`, so **only the fields below are ever sent to us**: the contact of the
employer, the contact of the centre and the text of the advert are in the list, and are not asked for.

THE DATES. `active_until` is the last day. The list keeps adverts past it for some days: they are counted and
never emitted. With no last day, an advert is closed 60 days after its posting.

THE RECORD. `place` and `pay` are what the employer typed («Ilica 20, Zagreb», «6,56 EUR ZA 2026, 7,06 EUR ZA
2027.»), not parsed: an address often names no town. A telephone or an e-mail typed there is blanked.
`contract` is always «student»: these jobs go through a student's contract with the centre.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _site import declare
from _ua import UA
import _withheld
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.sczg.unizg.hr"
BASE = f"https://{HOST}"
LIST = "/wp-json/wp/v2/jobs"
PER_PAGE = 100
STALE_DAYS = 60
META = ("company_name", "city", "active_until", "payment_rate", "payment_other", "work_start", "work_end", "work_hours",
        "positions")
FIELDS = ",".join(("id", "date_gmt", "slug", "title", "categories") + tuple("meta." + m for m in META))

# The categories of the site's own menu, read 2026-12-10.
CATEGORIES = {238: "Administrativni poslovi", 382: "Advent Zagreb", 239: "Fizički poslovi",
              248: "Instrukcije; Poduke; Rad s djecom", 291: "IT poslovi", 240: "Poslovi čišćenja",
              241: "Promidžba; Marketing", 242: "Rad u proizvodnji", 243: "Razni poslovi", 244: "Skladišni poslovi",
              245: "Trgovina; Prodaja", 247: "Turizam", 246: "Ugostiteljstvo"}

MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = _withheld.phone(r"(?:(?:\+|00)\s?385|0)[\s()/.-]*\d(?:[\s()/.-]?\d){6,9}", seven=True)
# «01.01.2027», «8.00-17.00» and «18 10 000 Zagreb», which read like a telephone number
DATE = re.compile(r"((?<!\d)(?:\d{1,2}\.\s?\d{1,2}\.\s?20\d\d|(?:[01]?\d|2[0-4])[.:][0-5]\d\s?[-–]\s?(?:[01]?\d|2[0-4])[.:][0-5]\d|10 000(?= zagreb))(?!\d))", re.I)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "categories", "contract", "pay",
        "hours", "starts", "ends", "positions", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sczg] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(code, body, the total the list states in `X-WP-Total`, or None). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            total = r.headers.get("X-WP-Total") or ""
            return r.getcode(), decode_body(r.read(), r.headers)[0], int(total) if total.isdigit() else None
    except urllib.error.HTTPError as e:
        return e.code, "", None
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, "", None


def text(s):
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip()
    bits = DATE.split(MAIL.sub("[e-mail withheld]", s))
    return "".join(b if k % 2 else PHONE.sub("[telephone withheld]", b) for k, b in enumerate(bits)) or None


def plain(s):
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("đ", "d"))
    return "".join(c for c in s if not unicodedata.combining(c))


def iso(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10])
    except (TypeError, ValueError):
        return None


def record(j):
    m = j.get("meta") if isinstance(j.get("meta"), dict) else {}
    title = text((j.get("title") or {}).get("rendered"))
    if not (j.get("id") and j.get("slug") and title):
        return None
    posted, closes = iso(j.get("date_gmt")), iso(m.get("active_until"))
    pay = " · ".join(x for x in (text(m.get("payment_rate")), text(m.get("payment_other"))) if x)
    return {"source": "sczg", "country": "HR", "ledger_id": f"sczg:{j['id']}", "id": str(j["id"]),
            "url": f"{BASE}/poslovi/{j['slug']}", "title": title, "employer": text(m.get("company_name")),
            "place": text(m.get("city")), "categories": [CATEGORIES.get(c, str(c)) for c in j.get("categories") or []] or None,
            "contract": "student", "pay": pay or None, "hours": text(m.get("work_hours")), "starts": text(m.get("work_start")),
            "ends": text(m.get("work_end")), "positions": text(m.get("positions")),
            "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None}


def cmd_categories(a):
    for n, name in CATEGORIES.items():
        print(json.dumps({"id": n, "category": name}, ensure_ascii=False))


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    want = None
    if a.category:
        want = next((v for k, v in CATEGORIES.items() if plain(a.category) in (plain(v), str(k))), None)
        if not want:
            die(f"--category {a.category!r} is not one of the site's. They are printed by: sczg.py categories")
    seen, total, n, bad = set(), None, 0, None
    emitted = closed = stale = undated = other = repeats = unreadable = 0
    while True:
        n += 1
        url = f"{BASE}{LIST}?" + urllib.parse.urlencode({"per_page": PER_PAGE, "page": n, "_fields": FIELDS}, safe=",")
        code, body, said = get(url)
        try:
            got = json.loads(body) if code == 200 else None
        except ValueError:
            got = None
        if not isinstance(got, list) or (n == 1 and not got):
            if n == 1:
                die(f"{url.split('&_fields')[0]}: HTTP {code}, no list of adverts — "
                    f"{'the answer changed; a misreading, not an empty board' if code == 200 else 'it was not read'}.", EXIT_PARTIAL)
            bad = n
            note(f"page {n}: HTTP {code}, no list of adverts — this page and those after it are unread.")
            break
        total = said if said is not None else total
        for j in got:
            rec = record(j) if isinstance(j, dict) else None
            if not rec:
                unreadable += 1
                continue
            if rec["id"] in seen:
                repeats += 1
                continue
            seen.add(rec["id"])
            if rec["closes"] and rec["closes"] < today.isoformat():
                closed += 1
                continue
            if not rec["closes"] and (not rec["posted"] or (today - iso(rec["posted"])).days > STALE_DAYS):
                stale += 1
                continue
            if (want and want not in (rec["categories"] or [])) or (
                    a.word and plain(a.word) not in plain(f"{rec['title']} {rec['employer'] or ''}")):
                other += 1
                continue
            undated += not rec["closes"]
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False), flush=True)
            emitted += 1
        if len(got) < PER_PAGE or (total is not None and n * PER_PAGE >= total):
            break
    left = None if total is None or bad else max(0, total - len(seen) - unreadable)
    note(f"**{emitted} emitted** of {total if total is not None else 'an unstated number'} the list states, {len(seen)} distinct "
         f"read over {n} page(s). Set aside: {closed} past their last day, {stale} undated and older than {STALE_DAYS} days, "
         f"{other} outside the filter asked, {repeats} repeat(s). {undated} emitted without a last day. "
         f"{unreadable} advert(s) unreadable, {f'every page from {bad} on unread' if bad else 'no page unread'}. "
         f"{f'{left} stated but not met. ' if left else ''}Student contracts only.")
    if bad or unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Student servis, University of Zagreb (Croatia): student jobs.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read the whole public list, 100 adverts a request")
    s_.add_argument("--category", help="one category, as `categories` prints it")
    s_.add_argument("--word", help="a word of the title or of the employer's name")
    s_.set_defaults(fn=cmd_list)
    sub.add_parser("categories", help="the site's categories").set_defaults(fn=cmd_categories)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
