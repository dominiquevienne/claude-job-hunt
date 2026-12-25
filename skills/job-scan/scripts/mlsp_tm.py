#!/usr/bin/env python3
"""Turkmenistan, the Ministry of Labour's employment portal (`mlsp.gov.tm`, «Iş üpjünçilik portaly») — its recent
vacancies, newest first (#2837).

  mlsp_tm.py list [--days N] [--pages N] [--limit N]

THE HOST is the one an official page links: the Turkmen embassy in Armenia's «Employment tools and labor market
prospects in 2026» links `https://mlsp.gov.tm/` for the Population Employment Portal.

THE LIST: `/filter_vacancies?page=N`, rendered by the server, 10 cards a page, newest first — 559 pages on
2026-12-23 (about 5 590 cards), the last of them posted 11.08.2023: **old posts stay listed**, and neither the card
nor the vacancy page carries a deadline or a status. So the walk stops at the first card posted more than `--days`
(default 60) before today, or at `--pages` (default 40); every run says which cut stopped it. The site states no
count; the pager's last page is said as the only figure it gives.

THE RECORD (the card only — no vacancy page is opened, no filter value is sent, no login): id, address
(`/vacancy/<id>`), title, pay as printed («2164 TMT») with its currency, the employer when the card names one, place,
posted day, country TM. The contacts sit behind login on the vacancy page and are never asked.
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
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

HOST = "mlsp.gov.tm"
LIST = f"https://{HOST}/filter_vacancies"
DAYS, PAGES = 60, 40
_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[mlsp-tm] {msg}", file=sys.stderr)


def page_url(n):
    return LIST if n == 1 else f"{LIST}?page={n}"


def is_list(url):
    return url == LIST or re.fullmatch(re.escape(LIST) + r"\?page=([2-9]|[1-9]\d{1,3})", url or "") is not None


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not a page of the vacancy list — never sent", EXIT_REFUSED)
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


def day_of(s):
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", (s or "").strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def last_page(body):
    got = [int(n) for n in re.findall(r"filter_vacancies\?page=(\d{1,5})", body or "")]
    return max(got) if got else None


def cards(body):
    """`[(id or None, record or None, posted day or None)]` in page order."""
    out = []
    for blk in re.findall(r'<div class="card mt-2"[^>]*>(.*?)</li>', body or "", re.S):
        ident = (re.search(r'<a href="(?:https://mlsp\.gov\.tm/|/)?vacancy/(\d{1,9})"', blk) or [0, None])[1]
        title = text((re.search(r"<h4[^>]*>(.*?)</h4>", blk, re.S) or [0, ""])[1])
        posted = day_of(text((re.search(r"Çap edilen senesi:\s*<span[^>]*>(.*?)</span>", blk, re.S) or [0, ""])[1]))
        if not (ident and title and posted):
            out.append((ident, None, posted))
            continue
        pay = text((re.search(r'<p class="price">(.*?)</p>', blk, re.S) or [0, ""])[1])
        amount = re.fullmatch(r"(\d{1,7})\s*TMT", pay or "")
        place = text((re.search(r"Iş ýeriniň ýerleşýän ýeri:\s*<span[^>]*>(.*?)</span>", blk, re.S) or [0, ""])[1])
        out.append((ident, {
            "source": "mlsp-tm", "ledger_id": f"mlsp-tm:{ident}", "id": ident, "url": f"https://{HOST}/vacancy/{ident}",
            "title": title, "employer": text((re.search(r'<p class="cardBlueValue">(.*?)</p>', blk, re.S) or [0, ""])[1]),
            "place": place, "country": "TM", "posted": posted.isoformat(), "salary": pay,
            "salary_min": int(amount.group(1)) if amount else None,
            "salary_currency": "TMT" if amount else None,
        }, posted))
    return out


def cmd_list(a, get=fetch, today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    if a.days < 1 or a.pages < 1:
        die("--days and --pages: at least 1.", EXIT_REFUSED)
    cutoff = today - dt.timedelta(days=a.days)
    out, seen, broken, n, last, why = [], set(), 0, 0, None, None
    while n < a.pages:
        n += 1
        url = page_url(n)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        got = cards(body)
        if n == 1:
            last = last_page(body)
            if not got and '<div class="col-md-8' not in body:
                die(f"{url}: HTTP 200 and no vacancy column — the page changed.")
        for ident, r, posted in got:
            if posted is not None and posted < cutoff:
                why = f"the first card posted before {cutoff.isoformat()} (--days {a.days})"
                break
            if ident is not None and ident in seen:
                continue
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        if why:
            break
        if not got or last is None or n >= last:     # no pager: the list is one page
            why = "the end of the list"
            break
    else:
        why = f"--pages {a.pages}"
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on {n} page(s), stopped at {why}; the pager's last page was "
         f"{last if last is not None else 'not shown'}, and the site states no count"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if broken:
        note(f"{broken} card(s) did not read (no address, title or posted day).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Turkmenistan, mlsp.gov.tm: the recent vacancies of the employment portal.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies posted in the last --days, newest first")
    s_.add_argument("--days", type=int, default=DAYS)
    s_.add_argument("--pages", type=int, default=PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
