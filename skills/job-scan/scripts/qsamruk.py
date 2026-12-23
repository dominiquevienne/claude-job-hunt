#!/usr/bin/env python3
"""Kazakhstan, QSamruk.kz — the Samruk-Kazyna group's single recruiting platform (#2792).

  qsamruk.py list [--pages 60] [--limit N]

OFF BY DEFAULT. The platform's user agreement (§ 5.3.1, read 2026-12-23) forbids «any devices,
programs, procedures, algorithms and methods, automatic devices» to access or copy the portal's
content. The card carries `terms: forbids-automation`, so a scan runs this script only for a user
who has written `terms_acknowledged: true` (Q46/Q48).

THE ROUTE: the root states «Вакансий N». `/vacancy?page=N` is rendered on the server (Yii), 20 cards
a page, each `<div data-key="<id>"><a href="/vacancy/<id>" class="vacancy-item">` with the title,
the organisation, the employment type and place, the day published (`dd.mm.yyyy`), and the salary.
The list states no total and its pager shows a window of 10, so the run reads the root's N first and
walks the pages until one brings no new vacancy.

THE RECORD: id, address (`/vacancy/<id>`, never opened), title, organisation, employment type, place,
day published, salary when stated. The view count is not kept.

THE RULES: `User-agent: *` / `Allow: /` (2026-12-23 13:25:35Z).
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
import _refusal
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "qsamruk.kz"
ROOT = f"https://{HOST}/"
MAX_PAGES = 60

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of
# 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted"), "sweep": ("list",)}

CARD = re.compile(r'<div data-key="(\d{1,9})">\s*<a href="/vacancy/\1"[^>]*class="vacancy-item"(.*?)</a>\s*</div>', re.S)
NO_SALARY = re.compile(r"(?i)^зарплата не указана$")

_PACE = Pace(HOST, own=2.0)

REFUSED = {"board": "qsamruk", "host": "qsamruk.kz", "by": "terms", "clause": "§ 5.3.1",
           "says": "использовать любые устройства, программы, процедуры, алгоритмы и методы, автоматические устройства "
                   "или эквивалентные ручные процессы для доступа, приобретения, копирования или отслеживания содержания "
                   "Портала",
           "means": "[the user may not] use any devices, programs, procedures, algorithms and methods, automatic devices "
                    "or equivalent manual processes to access, acquire, copy or monitor the Portal's content",
           "note": "§ 6.1 says the agreement is accepted by registering on the Portal and/or by entering the personal "
                   "account; whether it binds a reader who never registers is not decided here",
           "at": "https://qsamruk.kz/page/privacy-policy", "read": "2026-12-23"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[qsamruk] {msg}", file=sys.stderr)


def page_url(n):
    return f"https://{HOST}/vacancy?page={n}"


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
    """The root's «Вакансий N», or None."""
    t = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " <> ", body or "")))
    m = re.search(r"Вакансий(?: <>)* ([\d \u00a0\u202f]{1,9}?) <>", t)
    if not m:
        return None
    digits = re.sub(r"\D", "", m.group(1))
    return int(digits) if digits else None


def card(ident, inner):
    """The record of one card, or None when it has no title."""
    title = text((re.search(r'<div class="title">(.*?)</div>', inner, re.S) or [None, ""])[1])
    org = re.search(r'<span class="org">(.*?)</span>\s*<div class="date">', inner, re.S)
    org_html = org.group(1) if org else ""
    kinds = [text(k) for k in re.findall(r'<span class="type-work">(.*?)</span>', org_html, re.S)]
    employer = text(re.split(r"<i>", org_html, maxsplit=1)[0])
    day = re.search(r'<div class="date">\s*(\d{2})\.(\d{2})\.(\d{4})', inner)
    salary = text((re.search(r'<div class="salary">(.*?)</div>', inner, re.S) or [None, ""])[1])
    if not title:
        return None
    return {
        "source": "qsamruk", "ledger_id": f"qsamruk:{ident}", "id": ident,
        "url": f"https://{HOST}/vacancy/{ident}", "title": title, "employer": employer,
        "employment": kinds[0] if kinds else None, "place": kinds[1] if len(kinds) > 1 else None,
        "country": "KZ",
        "posted": f"{day.group(3)}-{day.group(2)}-{day.group(1)}" if day else None,
        "salary": None if (not salary or NO_SALARY.match(salary)) else salary,
    }


def cmd_list(a, get=fetch):
    code, body = get(ROOT)
    if code != 200:
        die(f"{ROOT}: HTTP {code}")
    total = stated(body)
    if total is None:
        die(f"{ROOT}: HTTP 200 and no «Вакансий N» — the page changed; the run would have nothing to hold the list against.")
    out, seen, broken, n, ended = [], set(), 0, 0, False
    while n < a.pages:
        n += 1
        code, body = get(page_url(n))
        if code != 200:
            die(f"{page_url(n)}: HTTP {code}")
        cards = CARD.findall(body)
        if n == 1 and not cards and total:
            die(f"{page_url(1)}: HTTP 200 and no vacancy card while the root states {total} — the markup changed.")
        new = 0
        for ident, inner in cards:
            if ident in seen:
                continue
            seen.add(ident)
            r = card(ident, inner)
            if r is None:
                broken += 1
                continue
            out.append(r)
            new += 1
        if not new:
            ended = True
            break
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on {n} page(s); the root states {total}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no title).")
        sys.exit(EXIT_PARTIAL)
    if not ended:
        note(f"stopped at the --pages bound ({a.pages}) with pages still bringing new vacancies.")
        return
    if len(out) < total:
        note(f"{total - len(out)} fewer than the root states.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Kazakhstan, QSamruk.kz: the Samruk-Kazyna group's vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies, against the root's «Вакансий N»")
    s_.add_argument("--pages", type=int, default=MAX_PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
