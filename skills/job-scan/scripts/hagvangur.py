#!/usr/bin/env python3
"""Hagvangur (`www.hagvangur.is`) — an Icelandic recruitment agency's vacancies («Laus störf»), read on its own list against the list on its front page.

  hagvangur.py list [--limit N]

ONE SHORT LIST, SERVED TWICE

`/jobs/` («Laus störf – Hagvangur») server-renders every vacancy the agency
holds as a `job-item-short` card — 12 on 2026-12-07 22:35 UTC, no pager.
The front page carries the same vacancies again in its slider (`job-card`),
also server-rendered. The rules (117 bytes) refuse only `/wp-admin/`.

THE WITNESS: the set of addresses read on `/jobs/` against the set the front
page's slider carries — two lists kept by the site itself. No count is
stated anywhere.

THE RECORD, FROM THE CARD: the slug (`/jobs/<slug>/`), title, address, the
card's short text. **The employer is never written as text** — the card
shows a logo image, and some titles end «– <company>»; neither is turned into
an employer here. «Almenn umsókn» (`/jobs/almenn-umsokn/`) is the agency's
open application, not a vacancy: it is emitted with `kind:
general_application`, every other card with `kind: vacancy`. The card
carries no contact; the ad page is not fetched. Requests go through `_gated`
(#1607), one a second.

Measured for #1460 (opened under #1373), 2026-12-07 22:30–22:40 UTC.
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

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "www.hagvangur.is"
BASE = "https://www.hagvangur.is"
LIST = BASE + "/jobs/"
FRONT = BASE + "/"
CARD_SPLIT = re.compile(r"<div class=['\"]job-item-short['\"]>")
LINK_RE = re.compile(r'href="(https://www\.hagvangur\.is/jobs/([^"/]+)/)"')
SLIDER_RE = re.compile(r'<a href="https://www\.hagvangur\.is/jobs/([^"/]+)/" class="job-title-link">')
OPEN_APPLICATION = "almenn-umsokn"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the cards of the
# run of 2026-12-07 22:40 UTC. No `employer`: the card never writes one as text.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "summary"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hagvangur] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "is,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def cards(body):
    out = []
    for block in CARD_SPLIT.split(body or "")[1:]:
        link = LINK_RE.search(block)
        title = re.search(r"<h2>(.*?)</h2>", block, re.S)
        if not link or not title:
            continue
        summary = re.search(r'<div class="job-item-short-text">(.*?)</div>', block, re.S)
        url, slug = link.groups()
        out.append({
            "source": "hagvangur", "country": "IS", "ledger_id": f"hagvangur:{slug}", "id": slug,
            "url": url,
            "title": text(title.group(1)),
            "summary": text(summary.group(1)) if summary else None,
            "kind": "general_application" if slug == OPEN_APPLICATION else "vacancy",
        })
    return out


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    rows, seen = [], set()
    for c in cards(body):
        if c["id"] not in seen:
            seen.add(c["id"])
            rows.append(c)
    if not rows:
        die(f"{LIST}: HTTP 200 and no vacancy card — the page changed shape.", EXIT_PARTIAL)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    vac = sum(1 for r in rows if r["kind"] == "vacancy")
    note(f"**{len(rows)} card(s) emitted** — {vac} vacanc(ies) and {len(rows) - vac} open application"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + "; no count is stated.")
    fcode, front = get(FRONT)
    if fcode != 200:
        note(f"the front page answered HTTP {fcode} — no witness this run.")
        return
    slider = set(SLIDER_RE.findall(front))
    if not slider:
        note("the front page's slider carried no card this run — no witness.")
    elif slider == seen:
        note(f"the front page's slider carries the same {len(slider)} address(es) — equal.")
    else:
        note(f"the front page's slider carries {len(slider)}: {len(seen - slider)} only on /jobs/, "
             f"{len(slider - seen)} only on the front — the two lists differ.")


def main():
    p = argparse.ArgumentParser(description="Hagvangur — the agency's /jobs/ list, witnessed by its front page's slider; no employer written as text.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy on the list")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
