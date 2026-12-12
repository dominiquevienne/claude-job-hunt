#!/usr/bin/env python3
"""Boss.az (`boss.az`) — Azerbaijan's leading job board, read through what its own search pages render on the server: the vacancy connection of each category page the site links, merged on the vacancy id, against the total its unfiltered search states.

  bossaz.py list [--limit N]

THE RULES: `User-Agent: *` `Allow: /`, `/search/*`, `/vacancies/*`; `Disallow` only
`/admin`, `/login`, `/signup`, `/profile`, `/bookmarks`.

THE PAGES: a Next.js App Router site. `/search/vacancies` renders in its flight data
(`self.__next_f`) an Apollo cache: `preloadedAds.vacancies`, a `VacancyConnection`
{totalCount, nodes, pageInfo} — 528 on 2026-12-08, the first 24 rendered; the rest
the browser asks through a GraphQL client whose address no loaded chunk names. So
the walk takes the category links `/vacancies` writes (`/search/vacancies?categoryIds=N`,
129 distinct) and reads each page's own connection: a category whose `totalCount`
exceeds what its page renders is counted and said, never paged.

THE RECORD: id, address (`/vacancies/<id>`, the site's own form — never opened), title
(`positionName`), employer (`name`), `place` (`location`, a city), pay (`salaryFrom`–
`salaryTo`, manat), category, `bumped` (`bumpedAt`). **`jobDescription`,
`requirements`, `email` and `phones` never leave.** Requests go through `_gated` (#1607);
three seconds between requests.

THE WITNESS: the unfiltered search's `totalCount`, compared with the distinct ids read.
**Exit 6 (`EXIT_PARTIAL`) after emitting** when fewer were read than it states, a
category renders fewer than its own total, or a category page gave no connection — on
2026-12-08 the 51 missing were exactly the 51 four categories do not render.

Measured for #1817, 2026-12-08 18:59–19:20 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "boss.az"
BASE = "https://boss.az"
INDEX = BASE + "/vacancies"
SEARCH = BASE + "/search/vacancies"
CATEGORY = re.compile(r'href="(/search/vacancies\?categoryIds=(\d+))"')
FLIGHT = re.compile(r'self\.__next_f\.push\((\[1,".*?"\])\)</script>', re.S)
KEY = '"preloadedAds":'

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the records of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


REFUSED = {"board": "bossaz", "host": "boss.az", "by": "terms", "clause": "§ 8.3",
           "says": "avtomatik proqramlarla giriş əldə etmək",
           "means": "gaining access with automatic programs is forbidden",
           "note": "the sentence stands in the section on software, which also covers the domain name and the site (§ 8.1); the doubt is read prudently",
           "at": "https://boss.az/pages/terms-conditions", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[bossaz] {msg}", file=sys.stderr)


def gate(url):
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def get(url):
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


def connection(body):
    """The page's own `preloadedAds.vacancies` connection, or None."""
    flight = []
    for m in FLIGHT.finditer(body or ""):
        try:
            flight.append(json.loads(m.group(1))[1])
        except (ValueError, IndexError, TypeError):
            continue
    text = "".join(flight)
    i = text.find(KEY)
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(text[i + len(KEY):])
    except ValueError:
        return None
    v = obj.get("vacancies") if isinstance(obj, dict) else None
    return v if isinstance(v, dict) and isinstance(v.get("nodes"), list) else None


def pay(n):
    lo, hi = n.get("salaryFrom"), n.get("salaryTo")
    if not lo and not hi:
        return None
    return "–".join(str(x) for x in (lo, hi) if x) + " AZN"


def record(n):
    return {
        "source": "bossaz", "country": "AZ", "ledger_id": f"bossaz:{n['id']}", "id": str(n["id"]),
        "url": f"{BASE}/vacancies/{n['id']}",
        "title": n.get("positionName"),
        "employer": n.get("name"),
        "place": n.get("location"),
        "pay": pay(n),
        "category": n.get("categoryId"),
        "bumped": (n.get("bumpedAt") or "")[:10] or None,
    }


def cmd_list(a):
    code, body = get(SEARCH)
    if code != 200:
        die(f"{SEARCH}: HTTP {code}")
    main = connection(body)
    if main is None:
        die(f"{SEARCH}: HTTP 200 and no `preloadedAds` connection — the page changed shape.", EXIT_PARTIAL)
    total = main.get("totalCount")
    kept, seen = [], set()

    def take(nodes):
        for n in nodes:
            if isinstance(n, dict) and n.get("id") is not None and n["id"] not in seen:
                seen.add(n["id"])
                kept.append(record(n))

    take(main["nodes"])
    code, body = get(INDEX)
    if code != 200:
        die(f"{INDEX}: HTTP {code}", EXIT_PARTIAL)
    cats = list(dict.fromkeys(CATEGORY.findall(body or "")))
    short, failed = [], []
    for path, cid in cats:
        code, body = get(BASE + path)
        c = connection(body) if code == 200 else None
        if c is None:
            failed.append(cid)
            continue
        take(c["nodes"])
        if isinstance(c.get("totalCount"), int) and c["totalCount"] > len(c["nodes"]):
            short.append((cid, c["totalCount"] - len(c["nodes"])))
    for r in kept[:a.limit] if a.limit else kept:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the unfiltered search and {len(cats)} category page(s): **{len(kept)} distinct vacancy(ies) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if short:
        note(f"{len(short)} category page(s) render fewer than their own total — {sum(m for _, m in short)} vacancy(ies) "
             f"not rendered there (categories {', '.join(c for c, _ in short[:10])}{'…' if len(short) > 10 else ''}); never paged.")
    if failed:
        note(f"{len(failed)} category page(s) gave no connection: {', '.join(failed[:10])}.")
    if isinstance(total, int):
        if len(kept) >= total:
            note(f"the search's own `totalCount` is {total} — {len(kept)} read" + (f", {len(kept) - total} more (the list moved)" if len(kept) > total else ", all of them") + ".")
        else:
            note(f"the search's own `totalCount` is {total} — **{total - len(kept)} not read**.")
    else:
        note("the search gave no `totalCount`" + ("; a zero here has no witness." if not kept else "."))   # #2366
    if total == 0 and not kept:
        note(stated_zero("the search's `totalCount` is 0"))   # #2366
    # the pilot, 2026-12-08: the gap goes in the exit code, not only in the card (as hanploi.py does)
    if short or failed or (isinstance(total, int) and len(kept) < total):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Boss.az (Azerbaijan) — every category's server-rendered vacancies, merged against the search's own total; no vacancy page, no description, no contact.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every vacancy the category pages render")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
