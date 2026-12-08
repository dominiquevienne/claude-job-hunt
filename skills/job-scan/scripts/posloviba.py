#!/usr/bin/env python3
"""Poslovi.ba (`www.poslovi.ba`, Bosnia and Herzegovina) — «Online berza poslova».

  posloviba.py jobs

THE LIST IS ONE POST, AND IT STATES ITS TOTAL

`/jobs` is a shell: its script posts the search form `#form_jobs` to
`/jobs/jobs_ajax/<page>` and drops the answer into `#jobs_ajax`. With the
form's defaults (`is_list=1`, empty keywords, `filter_sort=1`,
`filter_start=0`, `filter_stop=0`, no checkbox ticked — the «all» boxes carry
no name) page 0 answered **«Pronađeno je 22 rezultata pretrage»** and the
22 adverts, all of them, with no pager (2026-12-07). The run reads that page
and reports what it read against the stated count; a page that states more
than it carries is a PARTIAL run, never a smaller board.

EACH ROW

`<a class="item-block" href="/job/<employer-slug>/<title-slug>-<id>">`, the
title in `<h4><span title>`, the employer in `h5.epl_name_list`, the place in
`span.status`, the deadline «Rok: 04.01.2027». Nothing beyond the row is read,
so no contact is carried.

The rules (`*`, six technical `Disallow`) declare no `Crawl-delay`; one request a
run, and 2 s are ours anyway.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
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

HOST = "www.poslovi.ba"
AJAX = f"https://{HOST}/jobs/jobs_ajax/0"
FORM = (("is_list", "1"), ("search_keywords", ""), ("filter_sort", "1"),
        ("filter_start", "0"), ("filter_stop", "0"))
STATED = re.compile(r"Pronađeno je(?:&nbsp;|\s)*<strong>\s*(\d+)\s*</strong>")
ROW = re.compile(r'(?s)<a class="item-block" href="(/job/[^"/]+/[^"]*-(\d+))">(.*?)</a>')
TITLE = re.compile(r'(?s)<h4[^>]*>\s*<span title="([^"]*)"')
EMPLOYER = re.compile(r'(?s)<h5 class="epl_name_list">(.*?)<span')
PLACE = re.compile(r'<span class="status" title="([^"]*)"')
DEADLINE = re.compile(r"Rok:(?:&nbsp;|\s)*<span>\s*(\d{2})\.(\d{2})\.(\d{4})\s*</span>")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1513: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[posloviba] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def post_list():
    gate(AJAX)
    _PACE.wait()
    req = urllib.request.Request(wire_url(AJAX), data=urllib.parse.urlencode(FORM).encode(), headers={
        "User-Agent": UA, "X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Accept-Language": "bs-BA,bs;q=0.9,hr;q=0.8,sr;q=0.7,en;q=0.6"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{AJAX}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def records(page):
    out = []
    for href, aid, body in ROW.findall(page):
        title = TITLE.search(body)
        emp = EMPLOYER.search(body)
        place = PLACE.search(body)
        dl = DEADLINE.search(body)
        out.append({
            "source": "posloviba", "country": "BA",
            "ledger_id": f"posloviba:{aid}", "id": aid,
            "url": urllib.parse.urljoin(AJAX, href),
            "title": text(html_mod.unescape(title.group(1))) if title else None,
            "employer": text(emp.group(1)) or None if emp else None,
            "location": text(html_mod.unescape(place.group(1))) or None if place else None,
            "closes": f"{dl.group(3)}-{dl.group(2)}-{dl.group(1)}" if dl else None,
        })
    return out


def cmd_jobs(a):
    code, page = post_list()
    if code != 200:
        die(f"{AJAX}: HTTP {code}.")
    s = STATED.search(page)
    if not s:
        die(f"{AJAX}: no «Pronađeno je N rezultata» — the answer changed; a misreading, not an empty board.",
            EXIT_PARTIAL)
    stated = int(s.group(1))
    seen, emitted, untitled = set(), 0, 0
    for r in records(page):
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if not r["title"]:
            untitled += 1
            continue
        print(json.dumps(r, ensure_ascii=False))
        emitted += 1
    short = stated - len(seen)
    note(f"the board states {stated}; {len(seen)} distinct read, {emitted} emitted, {untitled} without a title"
         + (f". **{short} fewer than the board states** — a pager this adapter does not read." if short > 0 else "."))
    if not emitted and stated:
        sys.exit(EXIT_BROKEN)
    if short > 0 or untitled:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Bosnian job adverts from Poslovi.ba, through the list its own page posts for.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every advert the board's list states")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
