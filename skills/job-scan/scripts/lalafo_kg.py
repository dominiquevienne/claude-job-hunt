#!/usr/bin/env python3
"""Lalafo (`lalafo.kg`) — Kyrgyzstan's classifieds, its «Вакансии» subcategory only (never «Резюме»), page by page.

  lalafo_kg.py list [--limit N] [--max-pages N] [--since-days N]

THE VACANCIES ARE A SUBCATEGORY; THE CATEGORY MIXES THEM WITH CVs

`/kyrgyzstan/rabota` («Работа», category 2074, «14 669 вакансий» on
2026-12-07 12:58 UTC) counts vacancies AND résumés together; its own link
section splits them into «Вакансии» (`/kyrgyzstan/vakansii`, category 2109)
and «Резюме» (`/kyrgyzstan/resume`, 2075). **The adapter reads 2109 only,
and keeps a card only when its `ad_label` is «Вакансия»** — a CV is never
collected (`job-scan`'s rule), and a card with another label is counted and
named, not emitted.

THE PAGES ARE SERVER-RENDERED, NEWEST UPDATE FIRST

`/kyrgyzstan/vakansii?page=N` carries a react-query `listingFeed` in
`__NEXT_DATA__`: 24 cards (20 a page plus promoted «VIP» ones that recur from
page to page — card 69849424 was on pages 1 and 2), ordered by `updated_time`
descending, and `_meta` = `{totalCount: 7807, pageCount: 391, perPage: 20}`.
A full walk is ~391 requests; `--since-days N` stops at the first page whose
non-promoted cards were all updated more than N days ago (for a daily run),
`--max-pages` bounds it.

**THE BOARD STATES TWO COUNTS, AND ONE OF THEM IS THE WITNESS**: the full
walk of 12:48–12:55 UTC emitted 6 594 distinct vacancies against the
subcategory's `ads_count` 6 607 (0.2 % apart) and the feed's `totalCount`
7 806. `ads_count` is compared, within a declared 1 %; `totalCount` is not a
count of distinct vacancies and is only printed.

THE RECORD: id, title, the description (scrubbed of e-mails and numbers,
#1238/#1321), city, salary (`price`, `currency`, «договорная» when
`is_negotiable`), created and updated times, the canonical URL
(`https://lalafo.kg<url>`). **`mobile`, `user`, `user_ids` and the
advertiser's name are never emitted** — every card carries a phone.

THE RULES (256 B) refuse to `*` only `*/ajax/*`, payment, two analytics APIs,
Next chunks, SVGs and fonts; the category path and its `?page=` are open,
certain. Cloudflare serves the pages with its background `jsd` script, not a
challenge (the page body is the listing). Redirects are re-gated (#1605).

Measured for #1556 (opened under #1375), 2026-12-07 12:55–13:05 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
from _zero import empty_first_page
import _gated  # #1607

HOST = "lalafo.kg"
BASE = "https://lalafo.kg"
LIST = BASE + "/kyrgyzstan/vakansii"
VACANCY_LABEL = "Вакансия"
NEXT_RE = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
# **A DATE IS KEPT ONLY WHEN THE WHOLE CANDIDATE IS ONE, AND A VALID ONE** — 07.12.2026: the guard
# copied from acbar kept any candidate that CONTAINED a date shape, and «+996 551 90-93-93» and
# «0(701)-86-06-04» crossed the scrub on the full walk (2 of 6 594 records).
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")


def is_date(s):
    m = DATE_RE.fullmatch(s.strip())
    if not m:
        return False
    if m.group(1):
        mo, d = int(m.group(2)), int(m.group(3))
    else:
        d, mo = int(m.group(4)), int(m.group(5))
    return 1 <= d <= 31 and 1 <= mo <= 12

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working. `city`, not `employer`: the card's
# only advertiser field is the user, which is never emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "city"), "sweep": ("list",)}

# **THE WITNESS IS `ads_count`, WITH A DECLARED TOLERANCE.** `RUN_CONTRACT` accepts only `fields`
# and `sweep` (`_contract.problems`), so the witness lives here, beside it. Established on the
# full walk of 2026-12-07 12:48–12:55 UTC, not supposed: 6 594 distinct «Вакансия» ids against
# `ads_count` 6 607 (13 apart, 0.2 %) and `totalCount` 7 806 — `ads_count` counts the
# subcategory's vacancies; `totalCount` is NOT a count of distinct vacancies (it exceeds the
# distinct ids by 1 212 on a walk that served 9 357 cards, promoted ones recurring), so it is
# printed and never compared. The tolerance covers a list that moves during a seven-minute walk.
WITNESS = "ads_count"
TOLERANCE = 0.01   # 1 %: five times the gap measured on the full walk


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[lalafo_kg] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "ru,ky;q=0.8"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def queries(body, url):
    m = NEXT_RE.search(body or "")
    if not m:
        die(f"{url}: HTTP 200 and no `__NEXT_DATA__` — the page changed shape (or a challenge was served).", EXIT_PARTIAL)
    try:
        qs = json.loads(m.group(1))["props"]["pageProps"]["dehydratedState"]["queries"]
    except (ValueError, KeyError, TypeError):
        die(f"{url}: `__NEXT_DATA__` without `dehydratedState.queries` — the page changed shape.", EXIT_PARTIAL)
    return qs


def feed(qs):
    """(cards, meta, ads_count) of the page's `listingFeed` and `listingAdsCount` queries."""
    cards, meta, count = None, {}, None
    for q in qs:
        k = q.get("queryKey") or [None]
        data = (q.get("state") or {}).get("data")
        if k[0] == "listingFeed" and isinstance(data, dict):
            pg = (data.get("pages") or [{}])[0]
            cards, meta = pg.get("items") or [], pg.get("_meta") or {}
        elif k[0] == "listingAdsCount" and isinstance(data, dict) and data.get("ads_count"):
            try:
                count = int(str(data["ads_count"]).replace(" ", ""))
            except ValueError:
                pass
    return cards, meta, count


def scrub(s):
    """Contacts out of an advertiser's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def iso(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if isinstance(ts, (int, float)) and ts > 0 else None


def th(n):
    return f"{n:,}".replace(",", " ")


def record(c):
    ident = c.get("id")
    description, took = scrub((c.get("description") or "").strip() or None)
    took = sorted(set(took + (["telephone"] if (c.get("mobile") or "").strip() else [])))
    r = {
        "source": "lalafo_kg", "country": "KG", "ledger_id": f"lalafo_kg:{ident}", "id": str(ident),
        "url": BASE + (c.get("url") or f"/kyrgyzstan/ads/x-id-{ident}"),
        "title": (c.get("title") or "").strip() or None,
        "city": c.get("city") or None,
        "salary": None if c.get("is_negotiable") or not c.get("price") else c.get("price"),
        "salary_negotiable": bool(c.get("is_negotiable")),
        "currency": c.get("currency") or None,
        "created": iso(c.get("created_time")),
        "updated": iso(c.get("updated_time")),
        "promoted": bool(c.get("is_vip")),
        "description": description[:20000] if description else None,
        # the card's own `mobile` is never emitted; it is named here when the card carried one
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.since_days)).timestamp() if a.since_days else None
    rows, seen, served, other, page, total, count, pages = [], set(), 0, {}, 1, None, None, None
    while True:
        url = LIST if page == 1 else f"{LIST}?page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        cards, meta, c = feed(queries(body, url))
        if cards is None:
            die(f"{url}: no `listingFeed` query — the page changed shape.", EXIT_PARTIAL)
        if page == 1:
            total, pages, count = meta.get("totalCount"), meta.get("pageCount"), c
            if not cards:
                die(empty_first_page("lalafo_kg", "", "vacancy", where=url), EXIT_PARTIAL)
        if not cards:
            break
        served += len(cards)
        for card in cards:
            label = card.get("ad_label")
            if label != VACANCY_LABEL:
                other[label] = other.get(label, 0) + 1
                continue
            if card.get("id") is None or card["id"] in seen:
                continue
            seen.add(card["id"])
            rows.append(record(card))
        if cutoff and all((x.get("updated_time") or 0) < cutoff for x in cards if not x.get("is_vip")):
            note(f"page {page}: every non-promoted card updated before the --since-days {a.since_days} cutoff — the walk stops.")
            break
        if (pages and page >= pages) or (a.max_pages and page >= a.max_pages):
            break
        page += 1
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{served} card(s) over {page} page(s); **{len(rows)} distinct vacancy id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if other:
        note("cards with another label, not emitted: " + ", ".join(f"«{k}» {v}" for k, v in sorted(other.items(), key=str)) + ".")
    n = len(rows)
    note(f"the feed's `totalCount` {th(total) if total is not None else '—'} is not a count of distinct vacancies — printed, not compared.")
    if count is None:
        note("no `ads_count` stated this run — no witness.")
        return
    gap = abs(count - n)
    if a.since_days or a.max_pages:
        note(f"{th(n)} emitted under a bounded walk; the board states {th(count)} (`ads_count`) — not compared.")
    elif gap <= TOLERANCE * count:
        note(f"{th(n)} emitted, the board states {th(count)} (`ads_count`) — {th(gap)} apart, within the declared {TOLERANCE:.0%}.")
    else:
        note(f"{th(n)} emitted, the board states {th(count)} (`ads_count`) — {th(gap)} apart, BEYOND the declared {TOLERANCE:.0%}.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Lalafo — the «Вакансии» subcategory of lalafo.kg, page by page; CVs never read; the advertiser's phone never emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every vacancy — /kyrgyzstan/vakansii?page=N, newest update first")
    s.add_argument("--limit", type=int)
    s.add_argument("--max-pages", type=int)
    s.add_argument("--since-days", type=int, help="stop at the first page whose non-promoted cards are all older than N days")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
