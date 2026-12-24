#!/usr/bin/env python3
"""Russia, Remote-job.ru (`remote-job.ru`) — remote-work vacancies, through the site's own GET search for a text (#2795).

  remotejob.py list --text TEXT [--pages 60] [--limit N]

THE ROUTE: the search form is a GET (Q88), `/search?search[query]=<text>&search[searchType]=vacancy`. The type is
always `vacancy`: the same form searches résumés, tasks and portfolios, and this script never asks for those. The
answer is rendered on the server: «Найдено вакансий: N», then 20 `div.vacancy_item` a page, each with
`/vacancy/show/<id>/<slug>`, the title (the site appends « (удаленная работа)»), the day with its year, the
company when given, the salary in an `<h3>`, and an excerpt. The pager links `…&page=N`; the run follows the next
one the page gives, and nothing else.

THE RECORD: id, address (never opened), title (the suffix and the search highlight removed), company, the day,
salary as written. The excerpt is not kept. `place` is «remote», as every vacancy here is.

THE RULES: `User-agent: *` leaves `/search` open (2026-12-23 14:09:36Z; `server: ddos-guard`, which answered 200 with
no challenge). THE TERMS (`/article/agreement`, 14:10:27Z): deals between customer and contractor, nothing on
automated access (`no-clause`).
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

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "remote-job.ru"
MAX_PAGES = 60
SUFFIX = re.compile(r"\s*\(удаленная работа\)\s*$", re.I)
MONTHS = {"января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6, "июля": 7, "августа": 8,
          "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[remotejob] {msg}", file=sys.stderr)


def search_url(q, n=1):
    params = [("search[query]", q), ("search[searchType]", "vacancy")] + ([("page", str(n))] if n > 1 else [])
    return f"https://{HOST}/search?" + urllib.parse.urlencode(params)


def is_search(url):
    """Only a vacancy search of this host is asked."""
    p = urllib.parse.urlsplit(url)
    q = urllib.parse.parse_qs(p.query)
    return ((p.scheme, p.netloc, p.path) == ("https", HOST, "/search") and q.get("search[searchType]") == ["vacancy"]
            and len(q.get("search[query]", [])) == 1 and set(q) <= {"search[query]", "search[searchType]", "page"})


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_search(url):
        die(f"{url}: not a vacancy search of {HOST} — never sent", EXIT_REFUSED)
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
    m = re.search(r"Найдено вакансий:\s*([\d\s\u00a0]{1,12}?)\s*<", body or "")
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def day_of(s):
    m = re.fullmatch(r"(\d{1,2})\s+(\S+)\s+(\d{4}),?", (s or "").strip())
    if not m or m.group(2).lower() not in MONTHS:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"


def cards(body):
    """`[(id or None, record or None)]` in page order."""
    out = []
    for blk in (body or "").split('<div class="vacancy_item">')[1:]:
        link = re.search(r'<a target="_blank" href="/vacancy/show/(\d{1,10})/([a-z0-9-]{1,200})"\s*>(.*?)</a>', blk, re.S)
        if not link:
            out.append((None, None))
            continue
        ident = link.group(1)
        title = text(re.sub(r"</?span\b[^>]*>", "", link.group(3)))
        title = SUFFIX.sub("", title or "") or None
        if not title:
            out.append((ident, None))
            continue
        smalls = re.findall(r"<small\b[^>]*>(.*?)</small>", blk, re.S)
        when = text(smalls[0]) if smalls else None
        company = text(smalls[1]) if len(smalls) > 1 else None
        pay = text((re.search(r"<h3>(.*?)</h3>", blk, re.S) or [0, ""])[1])
        out.append((ident, {
            "source": "remotejob", "ledger_id": f"remotejob:{ident}", "id": ident,
            "url": f"https://{HOST}/vacancy/show/{ident}/{link.group(2)}", "title": title, "employer": company,
            "place": "remote", "country": "RU", "posted": day_of(when),
            "salary": None if not pay or re.match(r"(?i)з\.п\. не указана", pay) else pay,
        }))
    return out


def next_page(body, q, n):
    want = search_url(q, n + 1)
    for h in re.findall(r'href="\s*(/search\?[^"]*?)\s*"', body or ""):
        url = f"https://{HOST}" + htmlmod.unescape(h)
        if url == want:
            return url
    return None


def cmd_list(a, get=fetch):
    q = (a.text or "").strip()
    if not q or len(q) > 100:
        die("--text: a search text of 1 to 100 characters is expected.", EXIT_REFUSED)
    url = search_url(q)
    out, seen, broken, n, total, ended = [], set(), 0, 0, None, False
    while url and n < a.pages:
        n += 1
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        if n == 1:
            total = stated(body)
            if total is None:
                die(f"{url}: HTTP 200 and no «Найдено вакансий: N» — the page changed, or a challenge was served.")
        got = cards(body)
        if n == 1 and total and not got:
            die(f"{url}: HTTP 200, the site states {total} and no vacancy card was read — the markup changed.")
        for ident, r in got:
            if ident is not None and ident in seen:
                continue
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        url = next_page(body, q, n)
        ended = url is None
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"«{q}»: {len(out)} vacancy(ies) read on {n} page(s), the site states {total}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no address or title).")
        sys.exit(EXIT_PARTIAL)
    if not ended:
        note(f"stopped at the --pages bound ({a.pages}) with a next page still linked.")
        return
    if len(out) < total:
        note(f"{total - len(out)} fewer than the site states.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Russia, Remote-job.ru: remote vacancies for a search text.")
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
