#!/usr/bin/env python3
"""Njoftime.com (`www.njoftime.com`), job-offer forums: «ofroj vende pune» (14) and «oferta pune
Premium» (44) only — **never «kerkoj vend pune»** (35, people offering themselves).

  njoftime.py list [--full] [--pages N] [--days 60] [--limit N]

THE RULES (#1991): ClaudeBot is **named and refused**; Claude-User falls under `*`, which allows
the forums, their `page-N` and the threads. Every URL is guarded with `agents=("claude-user",)`.
The forum's filter form is a POST and is never sent.

THE ROUTE: `/forums/ofroj-vende-pune.14/` and `/forums/oferta-pune-premium.44/`, then `page-N/`
as each writes it (132 and 9 on 2026-12-09). **By default a sample**, the first `--pages` (3) of
each forum; `--full` walks every page named. No thread page is opened.

WHAT LEAVES (user-posted classifieds): **title, place, date and the thread URL only** — never the
post body, the snippet, a phone or an e-mail (#75).

THE COUNTRY, PER THREAD, FROM THE FORUM'S OWN PLACE LIST (pilot, 2026-12-09). A row shows its
place (`field-location`, «Tirane») but no country, and the thread page shows none either. The
forum's own place select (`custom_fields[field_3]`) groups its places under separators:
Albanian places first, then «---Kosove---», «---Maqedoni---», «---Mal i Zi---». **That grouping is
read from each forum page at run time**: a place before the first country separator → `AL`, under
«Kosove» → `XK`. A place under another group (Macedonia, Montenegro) is counted by its group and
not emitted, no instance being exercised there; a place in no group («Itali», «Shqiperi» without a
town, none) is **set aside as unplaced and counted**. `cities` is the place as read.

AGE: each row writes its start date («09.12.2026, 18:03»); a thread started before the window
(`--days`, 60) is counted apart and not emitted. 2 s between requests.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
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

HOST = "www.njoftime.com"
BASE = f"https://{HOST}"
FORUMS = ("/forums/ofroj-vende-pune.14/", "/forums/oferta-pune-premium.44/")   # never kerkoj-vend-pune.35
SAMPLE_PAGES = 3
WINDOW_DAYS = 60
GROUPS = {"Kosove": "XK", "Maqedoni": "MK", "Mal i Zi": "ME"}   # the separators' own words → a code
EMITTED_COUNTRIES = ("AL", "XK")
ROW = re.compile(r'<div class="structItem structItem--thread[^"]*"[^>]*>(.*?)(?=<div class="structItem structItem--thread|\Z)', re.S)
TITLE = re.compile(r'<a href="(/threads/[^"]*?\.(\d+)/)"[^>]*data-tp-primary="on"[^>]*>(.*?)</a>', re.S)
PLACE = re.compile(r'data-field="field-location">\s*<dd>(.*?)</dd>', re.S)
DATE = re.compile(r'itemprop="datePublished">\s*(\d{2})\.(\d{2})\.(\d{4})')

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "cities", "posted", "forum")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[njoftime] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    if "kerkoj-vend-pune" in parts.path:
        die(f"{url}: «kerkoj vend pune» is people offering themselves (#1991), never read.", EXIT_REFUSED)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "sq,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def place_table(page):
    """{place label: country code} read from the forum's own place select and its separators."""
    m = re.search(r'<select[^>]*name="custom_fields\[field_3\]\[\]"[^>]*>(.*?)</select>', page, re.S)
    if not m:
        return {}
    table, current = {}, "AL"
    for value, label in re.findall(r'<option value="([^"]*)"[^>]*>\s*([^<]*)', m.group(1)):
        label = text(label)
        sep = re.fullmatch(r"-{2,}\s*(.*?)\s*-{2,}", label)
        if sep:
            current = GROUPS.get(sep.group(1), current if sep.group(1).lower().startswith(("plazh", "sipas")) else None)
            continue
        if value in ("", "0") or current is None:
            continue
        table[label] = current
    return table


def rows(page):
    out = []
    for block in ROW.findall(page):
        t = TITLE.search(block)
        if not t:
            continue
        p, d = PLACE.search(block), DATE.search(block)
        out.append({"id": t.group(2), "url": BASE + t.group(1), "title": text(t.group(3)) or None,
                    "place": (text(p.group(1)) if p else "") or None,
                    "posted": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else None})
    return out


def pages_named(page, forum):
    return {int(n) for n in re.findall(r'href="' + re.escape(forum) + r'page-(\d+)/?"', page)}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = (today - datetime.timedelta(days=a.days)).isoformat()
    seen, emitted, unread, pages_read = set(), collections.Counter(), [], 0
    aside = collections.Counter()
    for forum in FORUMS:
        table, last, n = None, 1, 1
        cap = None if a.full else a.pages
        while n <= last and (cap is None or n <= cap):
            url = BASE + forum + ("" if n == 1 else f"page-{n}/")
            code, page = get(url)
            got = rows(page) if code == 200 else []
            if not got:
                if n == 1:
                    die(f"{url}: HTTP {code}, no thread row — the markup changed; a misreading, not an empty forum.", EXIT_PARTIAL)
                unread.append(url)
                note(f"{url}: HTTP {code}, no thread row — not read, named here")
                break
            pages_read += 1
            table = table or place_table(page)
            if not table:
                die(f"{url}: no place list (field_3) — the country of a thread cannot be decided; stopping.", EXIT_PARTIAL)
            last = max([last] + list(pages_named(page, forum)))
            for r in got:
                if r["id"] in seen:
                    continue
                seen.add(r["id"])
                if not r["posted"] or r["posted"] < cut:
                    aside["older than the window or undated"] += 1
                    continue
                cc = table.get(r["place"]) if r["place"] else None
                if cc is None:
                    aside["unplaced"] += 1
                    continue
                if cc not in EMITTED_COUNTRIES:
                    aside[f"placed in {cc}, not exercised"] += 1
                    continue
                if a.limit and sum(emitted.values()) >= a.limit:
                    continue
                rec = {"source": "njoftime", "country": cc, "ledger_id": f"njoftime:{r['id']}", "id": r["id"], "url": r["url"],
                       "title": r["title"], "cities": [r["place"]], "posted": r["posted"], "forum": forum.split("/")[2]}
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                emitted[cc] += 1
            n += 1
        note(f"{forum}: pages named up to {last}, {'all walked' if a.full else f'sample of {min(last, a.pages)}'}")
    note(f"{pages_read} page(s) read, {len(unread)} unread; {len(seen)} distinct thread(s); set aside: "
         f"{', '.join(f'{k} {v}' for k, v in sorted(aside.items())) or 'none'}; **emitted "
         f"{', '.join(f'{c} {emitted[c]}' for c in EMITTED_COUNTRIES)}** (window {a.days} days, from {cut}).")
    if not sum(emitted.values()):
        sys.exit(EXIT_BROKEN)
    if unread:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Njoftime.com: the two job-offer forums, country per thread from the forum's own place list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="read forums 14 and 44 (a sample by default)")
    s_.add_argument("--full", action="store_true", help="walk every page each forum names")
    s_.add_argument("--pages", type=int, default=SAMPLE_PAGES, help=f"sample size per forum (default {SAMPLE_PAGES})")
    s_.add_argument("--days", type=int, default=WINDOW_DAYS)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
