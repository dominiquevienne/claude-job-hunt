#!/usr/bin/env python3
"""kimeta (`www.kimeta.de`, Germany) — a SAMPLE: the first five offers of each landing page the site links itself.

  kimeta.py jobs [--limit N]

WHAT THE RULES OPEN TO US, AND WHAT THEY CLOSE

The rules (8 068 B, md5 `2a38f159040d`, 2026-12-08) refuse everything to `*`
and to `ClaudeBot`, and give **`Claude-User`** its own group: `Allow: /` with
fourteen refusals, among them **`/search`** — the result list and its paging —
and **`/display-job`** — every advert. Both are honoured: the adapter fetches
neither, ever. No sitemap exists (`/sitemap.xml` 404, no `Sitemap:` line).

WHAT IS LEFT, AND SO WHAT THIS IS

The home page links its own landing pages — `/stellenangebote-berlin`,
`/minijob`, `/teilzeit`, `/ausbildung` … — and each prints the first five
offers of its listing: «**1 - 5 von 66.709 Treffern**» for Berlin. `jobs` reads
the home page, then every single-segment page it links (nothing composed by us,
no permutation), keeps the pages that print «von N Treffern», and emits their
five cards. **The scope is declared on every run: five per landing page, N
read of M the pages state, the list and the adverts refused in writing.**
Decision of the pilot, 2026-12-08 (#1090), in line with `ecyl.py`.

EACH CARD

The employer (`span.text-primary`), the title (`h3`), the place (after the
map-pin icon), the date (`6.12.2026`) and the contract tags («Leiharbeit / Unbefristet / Festanstellung», «Vollzeit»). The record's `url`
is the card's `/display-job/<employer>/<title>/<id>.html` — **carried for a
person to open, never fetched**. No free text is carried.

No `Crawl-delay` is written for us; 2 s are ours.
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

HOST = "www.kimeta.de"
ROOT = f"https://{HOST}/"
CLOSED = ("/search", "/display-job")          # refused to Claude-User in writing: never fetched
ROOT_LINK = re.compile(r'href="(/[^"/?#]+)"')
STATED = re.compile(r"(\d[\d.]*)\s*-\s*(\d[\d.]*)\s*von\s*(\d[\d.]*)\s*Treffern")
CARD = re.compile(r'(?s)<li class="group rounded-md border[^"]*">(.*?)</li>')
HREF = re.compile(r'href="(/display-job/[^"]+/(\d+)\.html)"')
EMPLOYER = re.compile(r'(?s)<span class="text-primary">(.*?)</span>')
TITLE = re.compile(r"(?s)<h3[^>]*>(.*?)</h3>")
PLACE = re.compile(r'(?s)lucide-map-pin.*?</svg>(.*?)</span>')
WHEN = re.compile(r'<time>\s*(\d{1,2})\.(\d{1,2})\.(\d{4})\s*</time>')
TAG = re.compile(r'(?s)<em class="[^"]*rounded-full[^"]*">(.*?)</em>')
SCOPE = "first 5 per landing page; the list (/search) and the adverts (/display-job) are refused to Claude-User in writing"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1090: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-08: title, url,
# ledger_id on every offer emitted. **SCOPE: the first five of each landing page the home page links;
# the list (`/search`) and the adverts (`/display-job`) are refused to Claude-User by robots.txt.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kimeta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if any(parts.path == c or parts.path.startswith(c + "/") or parts.path.startswith(c + "?") for c in CLOSED):
        die(f"{url}: refused to Claude-User by the host's robots.txt, and never fetched.", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "de-DE,de;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def number(s):
    return int(re.sub(r"\D", "", s))


def landing_paths(root):
    """The single-segment pages the home page links, in its order, minus what the rules refuse to us."""
    out = []
    for p in ROOT_LINK.findall(root):
        p = html_mod.unescape(p)
        if p in out or p.startswith(CLOSED):
            continue
        if robots_allowed(HOST, p)["allowed"]:
            out.append(p)
    return out


def cards(page, landing):
    out = []
    for body in CARD.findall(page):
        href, title = HREF.search(body), TITLE.search(body)
        if not href or not title or not text(title.group(1)):
            out.append(None)
            continue
        emp, place, when = EMPLOYER.search(body), PLACE.search(body), WHEN.search(body)
        out.append({
            "source": "kimeta", "country": "DE",
            "ledger_id": f"kimeta:{href.group(2)}", "id": href.group(2),
            "url": f"https://{HOST}{html_mod.unescape(href.group(1))}",
            "title": text(title.group(1)),
            "employer": (text(emp.group(1)) or None) if emp else None,
            "location": (text(place.group(1)) or None) if place else None,
            "posted": f"{when.group(3)}-{int(when.group(2)):02d}-{int(when.group(1)):02d}" if when else None,
            "contract": " · ".join(t for t in (text(x) for x in TAG.findall(body)) if t) or None,
            "landing": landing,
            "listing_scope": SCOPE,
        })
    return out


def cmd_jobs(a):
    code, root = fetch(ROOT)
    if code != 200:
        die(f"{ROOT}: HTTP {code}.")
    paths = landing_paths(root)
    if not paths:
        die(f"{ROOT}: no page linked — the home page changed; a misreading.", EXIT_PARTIAL)
    seen, emitted, bad, landings, stated_sum, shown_sum, failed = set(), 0, 0, 0, 0, 0, []
    for path in paths:
        if a.limit and emitted >= a.limit:
            break
        url = f"https://{HOST}{path}"
        code, page = fetch(url)
        if code != 200:
            failed.append(f"{path}: HTTP {code}")
            continue
        page = page.replace("<!-- -->", "")
        st = STATED.search(page)
        if not st:
            continue                     # an information page, not a landing page
        landings += 1
        stated_sum += number(st.group(3))
        got = cards(page, path)
        shown = number(st.group(2)) - number(st.group(1)) + 1
        shown_sum += shown
        if len(got) != shown:
            failed.append(f"{path}: {len(got)} card(s) for {shown} shown")
        for rec in got:
            if rec is None:
                bad += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
    note(f"{len(paths)} page(s) linked from the home page, {landings} landing page(s) among them; "
         f"{shown_sum} card(s) shown of {stated_sum} the landing pages state (overlapping), {len(seen)} distinct, "
         f"{emitted} emitted, {bad} unreadable" + (f"; {len(failed)} FAILED ({'; '.join(failed[:3])})" if failed else "")
         + f". **A sample by design: {SCOPE}.**")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="kimeta's offers — the first five of each landing page; the list and the adverts are refused to us.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the five offers each landing page shows, from the pages the home page links")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
