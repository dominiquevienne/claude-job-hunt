#!/usr/bin/env python3
"""Russia, Карьерист.ру (`careerist.ru`) — the vacancies the site's own GET search returns for a text (#2794).

  careerist.py list --text TEXT [--pages 15] [--limit N]

OFF BY DEFAULT. The agreement «Соглашение по содействию в трудоустройстве» (`/news/infolicense/`, read
2026-12-23), § 9.7: «Не допускается использование программных средств (скриптов, роботов) для считывания
информации с Сайта». The card carries `terms: forbids-automation`, so a scan runs this script only for a
user who has written `terms_acknowledged: true` (Q46/Q48).

THE ROUTE: the site's search form is a GET (Q88), `/search/?category=vacancy&text=<text>`. The answer is
rendered on the server: an `<h1>` «297 вакансий: Python в Москве» (the count, and the region the site
applied: it chooses the region itself, and this script does not set one), then 30 cards a page
`<div class="list send-res-from-catalog-container" id="<id>">`. The pager's own links lead on
(`/jobs-python/?page=2`, …); the run follows the next one the page gives, and nothing else.

THE RECORD: id, address (`/vakansii/<slug>-<id>.html`, never opened), title, company (None when the card
says «Партнерские Вакансии», the site's reposts, flagged `partner`), place, the day (the card gives day and
month; the year is the latest that is not in the future), salary as written. The excerpt is not kept.

THE RULES: `User-agent: *` leaves the search open (2026-12-23 14:09:35Z).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "careerist.ru"
MAX_PAGES = 15
PARTNER = "Партнерские Вакансии"
MONTHS = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6, "июля": 7, "августа": 8,
          "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "place", "posted"), "sweep": ("list",)}

REFUSED = {"board": "careerist", "host": "careerist.ru", "by": "terms", "clause": "§ 9.7",
           "says": "Не допускается использование программных средств (скриптов, роботов) для считывания информации с Сайта.",
           "means": "the use of software (scripts, robots) to read information from the Site is not allowed.",
           "note": "§ 5.1.6 also forbids any software or procedure to navigate or search the site other than its built-in "
                   "search engine and ordinary public browsers",
           "at": "https://careerist.ru/news/infolicense/", "read": "2026-12-23"}

CARD = re.compile(r'<div class="list\s+send-res-from-catalog-container\s*" id="(\d{1,12})">')
HEAD = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[careerist] {msg}", file=sys.stderr)


def search_url(q):
    return f"https://{HOST}/search/?" + urllib.parse.urlencode({"category": "vacancy", "text": q})


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def fetch(url):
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
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def stated(body):
    """`(count, the heading)` from the search's `<h1>`, or None."""
    m = HEAD.search(body or "")
    h = text(m.group(1)) if m else None
    n = re.match(r"(\d[\d\s\u00a0]{0,9}?)\s+ваканси", h or "")
    return (int(re.sub(r"\D", "", n.group(1))), h) if n else None


def day_of(s, today):
    m = re.fullmatch(r"(\d{1,2})\s+(\S+)", (s or "").strip())
    if not m or m.group(2).lower() not in MONTHS:
        return None
    d, mo = int(m.group(1)), MONTHS[m.group(2).lower()]
    for y in (today.year, today.year - 1):
        try:
            got = dt.date(y, mo, d)
        except ValueError:
            continue
        if got <= today:
            return got.isoformat()
    return None


def cards(body, today):
    """`[(id, record or None)]` in page order."""
    out = []
    starts = [(m.start(), m.group(1)) for m in CARD.finditer(body)]
    for i, (pos, ident) in enumerate(starts):
        blk = body[pos:starts[i + 1][0] if i + 1 < len(starts) else len(body)]
        link = re.search(r'<a class="[^"]*vacancyLink" href="(https://careerist\.ru/vakansii/[a-z0-9-]+-' + ident
                         + r'\.html)"[^>]*>(.*?)</a>', blk, re.S)
        title = text(re.sub(r"</?em\b[^>]*>", "", link.group(2))) if link else None   # the search highlight, inline
        if not title:
            out.append((ident, None))
            continue
        company = text((re.search(r'<span class="card-text text-small hidden-md-up">(.*?)</span>', blk, re.S) or [0, ""])[1])
        place = text((re.search(r'<span class="text-muted room text-small">(.*?)</span></p>', blk, re.S) or [0, ""])[1])
        when = text((re.search(r'<div class="list-header">\s*<p[^>]*>(.*?)</p>', blk, re.S) or [0, ""])[1])
        pay = next((text(p) for p in re.findall(r'<p class="card-text">(.*?)</p>', blk, re.S)
                    if re.search(r"руб\.", p) and len(text(p) or "") < 60), None)
        out.append((ident, {
            "source": "careerist", "ledger_id": f"careerist:{ident}", "id": ident, "url": link.group(1),
            "title": title, "employer": None if company == PARTNER else company, "partner": company == PARTNER,
            "place": place, "country": "RU", "posted": day_of(when, today), "salary": pay,
        }))
    return out


def next_page(body, n):
    m = re.search(r'href="(https://careerist\.ru/[a-z0-9-]+/\?page=' + str(n + 1) + r')"', body)
    return m.group(1) if m else None


def cmd_list(a, get=fetch, today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    q = (a.text or "").strip()
    if not q or len(q) > 100:
        die("--text: a search text of 1 to 100 characters is expected.", EXIT_REFUSED)
    url = search_url(q)
    out, seen, broken, n, total, head, ended = [], set(), 0, 0, None, None, False
    while url and n < a.pages:
        n += 1
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        if n == 1:
            s = stated(body)
            if s is None:
                die(f"{url}: HTTP 200 and no «N вакансий» heading — the page changed.")
            total, head = s
        got = cards(body, today)
        if n == 1 and total and not got:
            die(f"{url}: HTTP 200, the heading states {total} and no vacancy card was read — the markup changed.")
        for ident, r in got:
            if ident in seen:
                continue
            seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        url = next_page(body, n)
        ended = url is None
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"«{head}»: {len(out)} vacancy(ies) read on {n} page(s), the site states {total}. The site chooses the region; "
         "this script sets none" + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title or address).")
        sys.exit(EXIT_PARTIAL)
    if not ended:
        note(f"stopped at the --pages bound ({a.pages}) with a next page still linked.")
        return
    if len(out) < total:
        note(f"{total - len(out)} fewer than the site states.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Russia, Карьерист.ру: the vacancies its search returns for a text.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies for a search text, against the count the site states")
    s_.add_argument("--text", required=True)
    s_.add_argument("--pages", type=int, default=MAX_PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
