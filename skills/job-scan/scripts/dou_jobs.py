#!/usr/bin/env python3
"""DOU Jobs (`jobs.dou.ua`) — the Ukrainian IT community's vacancy board, read on its own list and the «more» route its front calls.

  dou_jobs.py list [--limit N]

THE LIST COUNTS ITSELF; THE REST COMES FORTY AT A TIME

`/vacancies/` states its count («5015 вакансій» on 2026-12-07 15:55 UTC)
and serves the first 20 cards. The front loads the rest by
`POST /vacancies/xhr-load/` with the page's own CSRF token (`csrftoken`
cookie, `csrfmiddlewaretoken` field) and `count=<cards already shown>`; the
answer is JSON — `html` (40 more cards), `num`, `last`. The adapter does
exactly that, one request a second, until `last` is true or a batch adds
nothing new. The rules refuse only AJAX tracking, login and comment
endpoints (and, to Yandex alone, search queries); the list and this route
are open. The RSS feed (`/vacancies/feeds/`) carries the newest 50 only —
not a route to the whole list.

THE WITNESS: the list's own «N вакансій» against the distinct vacancy ids
read. The «hot» cards appear twice (a highlighted copy, `?from=list_hot`)
and are counted once.

THE RECORD, FROM THE CARD: the vacancy id, title, address (without the
`?from=` tracking query), employer and its DOU page, cities («віддалено» —
remote — is a place here), salary as written, the card's date («2 грудня»)
and its summary. The vacancy page is not fetched; the card carries no
contact. The cookie lives for the run only. Every request goes through
`_gated` (#1607).

Measured for #1491 (opened under #1386), 2026-12-07 15:52–16:05 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "jobs.dou.ua"
LIST = "https://jobs.dou.ua/vacancies/"
MORE = "https://jobs.dou.ua/vacancies/xhr-load/?"
CARD_RE = re.compile(r'<li class="l-vacancy[^"]*">(.*?)</li>', re.S)
VAC_RE = re.compile(r'href="(https://jobs\.dou\.ua/companies/([^/]+)/vacancies/(\d+)/)[^"]*"')
STATED_RE = re.compile(r"(\d[\d\s ]*)\s*ваканс", re.I)
MAX_BATCHES = 400   # 40 a batch: 16 000 cards, three times the board's size on 2026-12-07

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the cards
# of the run of 2026-12-07 16:03 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


REFUSED = {"board": "dou-jobs", "host": "jobs.dou.ua", "by": "terms", "clause": "§ 2.5",
           "says": "Зокрема, Ви зобов’язуєтеся не здійснювати доступ до Вебсайту через автоматизовані програмні засоби з "
                   "метою, з-поміж усього іншого, автоматичного збирання розміщеної на сайті інформації без згоди "
                   "Адміністрації.",
           "means": "in particular, you undertake not to access the website through automated software, among other things "
                   "to collect automatically the information placed on the site, without the administration's consent",
           "at": "https://dou.ua/legal/", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[dou_jobs] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_JAR = http.cookiejar.CookieJar()   # the run's own session: the CSRF cookie the list sets
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(_JAR))
_PACE = Pace(HOST, own=1.0)


def fetch(url, data=None):
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept-Language": "uk,en;q=0.5"}
    if data is not None:
        headers.update({"Referer": LIST, "X-Requested-With": "XMLHttpRequest"})
    req = urllib.request.Request(wire_url(url), data=data, headers=headers)
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def csrf():
    return next((c.value for c in _JAR if c.name == "csrftoken"), None)


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def cards(body):
    out = []
    for c in CARD_RE.findall(body or ""):
        m = VAC_RE.search(c)
        if not m:
            continue
        # the markup breaks lines INSIDE the tags (`<a\n\t\tclass="company" …`, 2026-12-07)
        t = re.search(r'<a\s+class="vt"[^>]*>(.*?)</a>', c, re.S)
        comp = re.search(r'<a\s+class="company"\s+href="([^"]+)"[^>]*>(.*?)</a>', c, re.S)
        sal = re.search(r'<span class="salary">(.*?)</span>', c, re.S)
        cities = re.search(r'<span class="cities[^"]*">(.*?)</span>', c, re.S)
        date = re.search(r'<div class="date">(.*?)</div>', c, re.S)
        info = re.search(r'<div class="sh-info">(.*?)</div>', c, re.S)
        ident = m.group(3)
        out.append({
            "source": "dou_jobs", "country": "UA", "ledger_id": f"dou_jobs:{ident}", "id": ident,
            "url": m.group(1),
            "title": text(t.group(1)) if t else None,
            "employer": text(comp.group(2)) if comp else None,
            "employer_url": comp.group(1) if comp else None,
            "places": [p.strip() for p in (text(cities.group(1)) or "").split(",") if p.strip()] if cities else [],
            "salary": text(sal.group(1)) if sal else None,
            "date": text(date.group(1)) if date else None,
            "summary": text(info.group(1)) if info else None,
        })
    return out


def cmd_list(a):
    code, body = fetch(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    m = STATED_RE.search(text(body) or "")
    stated = int(re.sub(r"\D", "", m.group(1))) if m else None
    rows, seen, raw = [], set(), 0

    def take(found):
        nonlocal raw
        new = 0
        for c in found:
            raw += 1
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            rows.append(c)
            new += 1
        return new

    first = cards(body)
    if not first:
        die(f"{LIST}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
    take(first)
    shown, batches, last = len(first), 0, False
    token = csrf()
    if not token:
        note("the list set no csrftoken cookie — only the first page is read this run.")
    while token and not last and batches < MAX_BATCHES:
        data = urllib.parse.urlencode({"csrfmiddlewaretoken": token, "count": shown}).encode()
        code, out = fetch(MORE, data)
        if code != 200:
            die(f"{MORE} (count={shown}): HTTP {code}", EXIT_PARTIAL)
        try:
            d = json.loads(out)
        except ValueError:
            die(f"{MORE} (count={shown}): HTTP 200 and not JSON — the route changed shape.", EXIT_PARTIAL)
        batches += 1
        found = cards(d.get("html"))
        last = bool(d.get("last"))
        if not found or not take(found):
            break
        shown += len(found)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{raw} card(s), the first page and {batches} «more» batch(es); **{len(rows)} distinct vacancy id(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if stated is None:
        note("the list states no «N вакансій» this run — no witness.")
    elif stated == len(rows):
        note(f"{len(rows)} read, the list states {stated} — equal.")
    else:
        note(f"{len(rows)} read, the list states {stated} — {abs(stated - len(rows))} "
             + ("short" if stated > len(rows) else "more than it states") + "; the list moves while it is walked.")


def main():
    p = argparse.ArgumentParser(description="DOU Jobs — /vacancies/ and the «more» route its front calls (POST, the page's own CSRF token); the list's «N вакансій» is the witness.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy on the list")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
