#!/usr/bin/env python3
"""Oson Ish (`osonish.uz`) — the job platform of Uzbekistan's Ministry of Employment, read on the pages its server renders: the national list and the fourteen region lists it links, 20 cards each, **a declared sample that the site's refused API, not we, bounds**.

  osonish.py list [--limit N]

THE RULES: `User-agent: *` `Allow: /`; refused in writing: `/api/`, `/admin/`, the
cabinet paths (`/*/seeker/`, `/*/hr/`) and `/resumes/` — whose comment says the CV pages
carry the seeker's name. `Crawl-delay: 1`.

WHY A SAMPLE: the list pages are Nuxt pages whose further rows come from
`https://osonish.uz/api/v1` (the page's own `apiBaseUrl`) — refused by `Disallow: /api/`,
for every route. The server renders the first 20 cards of `/vacancies` and of each
`/vacancies/by-region/<slug>` page that `/vacancies` links (14 on 2026-12-08); the run
reads those pages, at most 15 requests, one second apart. The sitemap's ~15 000 numeric
advert addresses carry no title and are not read. Nothing is composed: the region
addresses are taken from the national page.

THE RECORD: id, address (`/vacancies/<id>` — never opened), title, employer, pay as
printed, `place` — **the region and the district as the card prints them** (no street was
seen on the cards of 2026-12-08), `sector` (the card's badges: «state», «private»,
«social» — a job reserved for social categories), `posted`: the card's date, or its
relative form («N kun oldin», «kecha», «bugun») counted back from the run's date in
Tashkent (UTC+5, no daylight saving). Title and employer are the employer's own text:
scrubbed of e-mail addresses and telephone numbers (the shared ASCII bounds, #1812), and
`withheld_fields` / `contacts_withheld` say so on the record concerned. Requests go
through `_gated` (#1607).

THE WITNESS: each page's stated figure (its `<meta name="description">`: «14957 ta vakansiya
mavjud», «Navoiy viloyatida 343 ta bo'sh ish o'rni»), printed beside its rows,
and the sum of the regional figures beside the national one — compared with nothing: up
to 300 of ~15 000 is a sample, not a coverage ratio.

Measured for #1823, 2026-12-08 19:42–19:50 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

HOST = "osonish.uz"
BASE = "https://osonish.uz"
LIST = BASE + "/vacancies"
REGION = re.compile(r'href="(/vacancies/by-region/[a-z0-9-]+)"')
CARD_START = re.compile(r'<div class="bg-white rounded-\[20px\][^"]*"')
TITLE = re.compile(r'<h3[^>]*><a href="/vacancies/(\d+)"[^>]*>(.*?)</a></h3>', re.S)
EMPLOYER = re.compile(r'</h3><p class="[^"]*text-\[#959595\][^"]*"[^>]*>(.*?)</p>', re.S)
PAY = re.compile(r'<p class="text-base sm:text-lg font-medium[^"]*"[^>]*>(.*?)</p>', re.S)
PLACE = re.compile(r'alt="Location"[^>]*>\s*<span[^>]*>(.*?)</span>', re.S)
BADGE = re.compile(r'card-badge--([a-z]+)')
POSTED = re.compile(r'Joylashtirildi:\s*([^<]*)')
# the page's description: «14957 ta vakansiya mavjud» (national), «Navoiy viloyatida 343 ta bo'sh ish o'rni» (region)
STATED = re.compile(r'<meta name="description" content="[^"]*?(?<!\d)(\d[\d\s\xa0]*?)\s*ta (?:vakansiya|bo)')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")
TASHKENT = datetime.timezone(datetime.timedelta(hours=5))
MAX_REGIONS = 30

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[osonish] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)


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
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t).strip() or None


def today():
    return datetime.datetime.now(TASHKENT).date()


def posted(raw, day):
    """The card's date as ISO: a printed date, or a relative one counted back from `day`."""
    s = (raw or "").strip().lower()
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", s)
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    if s == "bugun" or re.fullmatch(r"\d+ (soat|daqiqa|soniya) oldin", s):
        return day.isoformat()
    if s == "kecha":
        return (day - datetime.timedelta(days=1)).isoformat()
    m = re.fullmatch(r"(\d+) kun oldin", s)
    if m:
        return (day - datetime.timedelta(days=int(m.group(1)))).isoformat()
    return None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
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


def cards(body, day):
    """(records, stated figure or None) of one list page — the cards are cut at their own container."""
    body = body or ""
    starts = [m.start() for m in CARD_START.finditer(body)] + [len(body)]
    out = []
    for a, b in zip(starts, starts[1:]):
        seg = body[a:b]
        t = TITLE.search(seg)
        if not t:
            continue  # a container that is not a vacancy (a promotion)
        title, t1 = scrub(text(t.group(2)))
        e = EMPLOYER.search(seg)
        employer, t2 = scrub(text(e.group(1)) if e else None)
        p, pl, d = PAY.search(seg), PLACE.search(seg), POSTED.search(seg)
        took = sorted(set(t1 + t2))
        r = {
            "source": "osonish", "country": "UZ", "ledger_id": f"osonish:{t.group(1)}", "id": t.group(1),
            "url": f"{BASE}/vacancies/{t.group(1)}",
            "title": title,
            "employer": employer,
            "pay": text(p.group(1)) if p else None,
            "place": text(pl.group(1)) if pl else None,
            "sector": sorted(set(BADGE.findall(seg))) or None,
            "posted": posted(d.group(1), day) if d else None,
        }
        if took:
            r["withheld_fields"] = took
            if withheld_a_contact(took):
                r["contacts_withheld"] = True
        out.append(r)
    s = STATED.search(body)  # the figure is in the page's description, not its visible text
    return out, (int(re.sub(r"\D", "", s.group(1))) if s else None)


def cmd_list(a):
    day = today()
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    first, national = cards(body, day)
    if not first and "ta vakansiya" not in body:
        die(f"{LIST}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
    regions = list(dict.fromkeys(REGION.findall(body)))[:MAX_REGIONS]
    kept, seen, repeats = [], set(), 0

    def keep(rows):
        nonlocal repeats
        for r in rows:
            if r["id"] in seen:
                repeats += 1
                continue
            seen.add(r["id"])
            kept.append(r)

    keep(first)
    stated, failed = {}, []
    for path in regions:
        code, page = get(BASE + path)
        if code != 200:
            failed.append(f"{path} (HTTP {code})")
            continue
        rows, n = cards(page, day)
        stated[path] = n
        keep(rows)
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the national list and {len(regions)} region list(s) the server renders: **{len(kept)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {repeats} repeat(s) across pages" if repeats else "")
         + " — **A SAMPLE**: every further page comes from /api/, refused in writing.")
    known = [n for n in stated.values() if isinstance(n, int)]
    note(f"stated: national {national if national is not None else 'none'}; the {len(known)} region figure(s) read sum to {sum(known)}"
         + " — printed, compared with nothing.")
    if not regions:
        note("the national page linked no region page — only its own cards were read.")
    if failed:
        note(f"**{len(failed)} region page(s) not read**: " + ", ".join(failed))
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Oson Ish (Uzbekistan, Ministry of Employment) — the national and region lists the server renders, a declared sample; no advert page, no CV.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the cards of the national page and of each region page it links")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
