#!/usr/bin/env python3
"""JobLab.by (`joblab.by`) — a Belarusian job board outside the HeadHunter network, read on the one list page its rules leave open: 30 rows against the figure the page states, **a declared sample that the rules, not we, bound**.

  joblab.py list [--host by|kg] [--limit N]

TWO INSTANCES OF ONE PLATFORM (#2826, 2026-12-24): `joblab.kg` (Kyrgyzstan) has the same `robots.txt`
layout, the same `/vacancy.php` and the same row markup as `joblab.by`, and its agreement is word for word
the Belarusian one but for the country (read from the owner's PDF, Q93). `--host by` (the default, keys
unchanged: `joblab:<id>`) or `--host kg` (`joblab-kg:<id>`, country KG). An unknown host is refused before
any request.

NOT THE HEADHUNTER NETWORK: the owner excluded the HeadHunter network on 14.09 by its
hosts (`hh.md`: `rabota.by`, `hh.ru`…). This host is not among them and its pages name
no `hh.ru` host.

THE RULES BOUND THE READING: `User-agent: *` refuses `/*?*` and `/search_vacancy.php`.
`/vacancy.php` is open; its pager (`?&page=N`), its 60/90-row views (`?&maxThread=`) and
its RSS (`?&submit=rss`) are all queries — **refused in writing**. One page is read; the
walk never goes further.

THE PAGE: `/vacancy.php` — «Поиск вакансий в Беларуси», 30 rows, newest first, and on
2026-12-08 «12741 вакансия» stated. Each row (`td.brd`): `p.prof` the title and
`/vacancy/<id>`, the pay with the city floated right, `p.org` the employer, `p.descr1` the
terms («Полный рабочий день · Опыт от 1 года»), and the date of publication.

THE RECORD: id, address, title, pay (as printed), place (the city as printed), employer,
terms, posted (ISO date from «8 декабря 2026, 17:36»). **`p.descr2` — the description
— is never emitted; no advert page is opened.** Requests go through `_gated` (#1607).

Measured for #1782, 2026-12-08 15:03–15:55 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

INSTANCES = {
    "by": {"host": "joblab.by", "country": "BY", "key": "joblab"},
    "kg": {"host": "joblab.kg", "country": "KG", "key": "joblab-kg"},
}
INSTANCE = dict(INSTANCES["by"], code="by")   # rewired by --host before any request
HOST = "joblab.by"
BASE = "https://joblab.by"
LIST = BASE + "/vacancy.php"


def use_instance(host):
    """`--host by|kg` or a hostname → HOST, BASE and LIST rewired; an unknown one is refused before any request."""
    global INSTANCE, HOST, BASE, LIST
    h = (host or "by").strip().lower()
    for k, i in INSTANCES.items():
        if h in (k, i["host"], "www." + i["host"]):
            INSTANCE = dict(i, code=k)
            HOST, BASE = i["host"], f"https://{i['host']}"
            LIST = BASE + "/vacancy.php"
            return INSTANCE
    die(f"--host {host!r}: not an instance this adapter reads — "
        + ", ".join(f"{k} ({i['host']})" for k, i in INSTANCES.items()))
ROW = re.compile(r'<td class="brd"[^>]*>(.*?)</td>', re.S)
TITLE = re.compile(r'<p class="prof"><a href="/vacancy/(\d+)"[^>]*>(.*?)</a>', re.S)
PAY = re.compile(r'<p style="padding-bottom:6px;">(.*?)<span style="float:right;">(.*?)</span>', re.S)
EMPLOYER = re.compile(r'<p class="org">(.*?)</p>', re.S)
TERMS = re.compile(r'<p class="descr1"[^>]*>(.*?)</p>', re.S)
# #2826, joblab.kg 2026-12-24 10:56:00Z: a row posted TODAY wraps its date in `<font color="#009900">`; an
# older row prints it bare — `<div class="small" style="float:right; padding-top:8px;">23 декабря 2026, 15:04`.
# The first pattern read only the first form: 7 dates on 30 rows. Both forms, inside the row's `div.small`.
DATE = re.compile(r'<div class="small"[^>]*>\s*(?:<font color="#[0-9A-Fa-f]{6}">)?\s*(\d{1,2}) ([а-я]+) (\d{4})')
STATED = re.compile(r"(\d[\d\s\xa0]*)\s*ваканси[яий]")
MONTHS = {m: i for i, m in enumerate(("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
                                       "сентября", "октября", "ноября", "декабря"), 1)}

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[joblab] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def get(url):
    gate(url)
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def rows(body):
    out, seen = [], set()
    for m in ROW.finditer(body or ""):
        b = m.group(1)
        t = TITLE.search(b)
        if not t or t.group(1) in seen:
            continue
        seen.add(t.group(1))
        p, e, k, d = PAY.search(b), EMPLOYER.search(b), TERMS.search(b), DATE.search(b)
        posted = None
        if d and d.group(2) in MONTHS:
            posted = f"{d.group(3)}-{MONTHS[d.group(2)]:02d}-{int(d.group(1)):02d}"
        out.append({
            "source": INSTANCE["key"], "country": INSTANCE["country"], "ledger_id": f"{INSTANCE['key']}:{t.group(1)}",
            "id": t.group(1),
            "url": f"{BASE}/vacancy/{t.group(1)}",
            "title": text(t.group(2)),
            "pay": text(p.group(1)) if p else None,
            "place": text(p.group(2)) if p else None,
            "employer": text(e.group(1)) if e else None,
            "terms": text(k.group(1)) if k else None,
            "posted": posted,
        })
    return out


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    found = rows(body)
    if not found and 'class="prof"' not in (body or ""):
        die(f"{LIST}: HTTP 200 and no vacancy row — the page changed shape.", EXIT_PARTIAL)
    for r in found[:a.limit] if a.limit else found:
        print(json.dumps(r, ensure_ascii=False))
    s = STATED.search(text(body) or "")
    stated = int(re.sub(r"\D", "", s.group(1))) if s else None
    note(f"the one list page the rules leave open: **{len(found)} vacancy row(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + " — **A SAMPLE**: `/*?*` is refused in writing, so the pager is never followed.")
    if stated is not None:
        note(f"the page states «{stated} вакансий» — printed beside the {len(found)} read, compared with nothing.")
    else:
        note("the page stated no figure" + ("; a zero here has no witness." if not found else "."))   # #2366
    if stated == 0 and not found:
        note(stated_zero("the page states 0 vacancies"))   # #2366


def main():
    p = argparse.ArgumentParser(description="JobLab.by (Belarus) and JobLab.kg (Kyrgyzstan), not the HeadHunter network — the one list page its rules leave open, a declared sample; no advert page, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the newest 30 rows")
    s_.add_argument("--host", help="by (default) · kg — the instance, or its hostname")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    use_instance(a.host)
    a.fn(a)


if __name__ == "__main__":
    main()
