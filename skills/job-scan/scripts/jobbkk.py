#!/usr/bin/env python3
"""Fetch Thai ads from JOBBKK — where page 5 000 answers 200 with page 5's ads.

Thailand's largest board by volume. **No key, no cookie, no browser**:
`robots.txt` is 275 bytes of `text/plain`, identical on the apex and on `www`,
and closes résumés, uploads, mail, captchas and `/jobs/apply/` — **nothing on
the listings, and no AI agent named**.

  GET /jobs/lists/<page>/หางาน,<keyword>,<province>,<category>.html
      → 200 text/html, ~1.2 MB, 25 result cards
  GET /jobs/detail/<company_id>/<jobpost_id>
      → 200 text/html, the ad, with an `application/ld+json` JobPosting

THE LISTING IS THE PAYLOAD. The page is a Next.js app and its flight data
carries **the whole record for each of the 25 cards** — `jobpost_id`,
`company_id`, `company_name`, `position`, the duties text, province, district,
`gmap_la`/`gmap_lo`, `salary_start`/`salary_end`, `job_format_type`,
`employment_type`, `created_at`, `updated_at`. One request buys 25 ads, so a
sweep costs one request per 25, not 26.

PAST THE END, THE BOARD REPEATS THE LAST PAGE FOR EVER. Measured on
*โปรแกรมเมอร์* (programmer) 2026-09-02:

    page 4     25 cards, distinct
    page 5     25 cards, distinct  ← the last real page
    page 200   the same 25 cards as page 5
    page 500   the same 25
    page 5000  the same 25

**No 404, no empty list, no error.** A sweep that pages until it gets nothing
back never stops, and every extra page adds 25 duplicates it has already seen.
This script compares each page's ids with the previous page's and stops when
they repeat — that is the only end-of-results signal this board gives.

The wall is **per search, not global**: *บัญชี* (accounting) and the unfiltered
listing were still returning distinct pages at page 20.

THE PAYLOAD SENDS A SALARY THE EMPLOYER ASKED TO HIDE. `salary_not_show` is
`"1"` on 18 ads of 133, and **17 of those 18 also carry `salary_start` and
`salary_end`**. The site does not display them. This adapter does not emit
them either — `salary_withheld: true`, and no figure. Reading a field the
operator sends is fair; publishing one it was asked to hide is not.

SINCE 2026-12 THE PAGE PAST THE END LISTS NOTHING OF ITS OWN: its `data` is
empty, its `suggest` holds 25 cards and its `total` is still the query's (144,
page 7 of six, 2026-12-10). The sweep stops there; the comparison above stays.

THE STORE WAS RENAMED BY 2026-12-10. Until then the payload said
`"jobpost_list":[…],"jobpost_list_suggest":[…],"total":N`; it now says, under
the same `"storeName":"jobListReducer"`, `"data":[…25…],"suggest":[…],"total":N,
"currentPage":P`. Same records, same three parts. Four more records sit BEFORE
the store (a random recommendation strip): they are not results and are not read.

AND THE PAGE CARRIES A "NO RESULTS" MESSAGE WHILE SHOWING RESULTS. The Thai
string *ขออภัยไม่พบตำแหน่งงานที่คุณค้นหา* — "sorry, no position found" — is in
the served HTML of a page with 25 ads, in a hidden template. **Never decide
emptiness by searching for it**; count the cards.

Everything here was verified against the live site on **2026-09-02**.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re

from _decode import decode_body
from _ldjson import absent_reason, one, postings
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _robots import allowed as robots_allowed, full_path

from _zero import empty_first_page, zero_note

BASE = "https://www.jobbkk.com"
LIST = "/jobs/lists/{page}/หางาน,{keyword},{province},{category}.html"
AD = "/jobs/detail/{company}/{job}"
from _ua import UA
from _open import stated_zero
import _gated  # #1607: redirects follow only where the rules allow the target

MAX_AGE = 60
PAGE_SIZE = 25
STORE = '"storeName":"jobListReducer"'
REF = re.compile(r"\$(?:[0-9a-f]+|undefined)")
# Next.js cuts the payload into several pushes, and nothing says a cut cannot fall inside a record.
JOINT = re.compile(r'"\]\)</script><script[^>]*>self\.__next_f\.push\(\[1,"')

ALL_PROVINCES = "ทุกจังหวัด"
ALL_CATEGORIES = "ทั้งหมด"

# **Two link forms, and only the second is served today.** On 2026-09-08
# every advertisement link on a result page is `/jobs/detailurgent/`;
# `/jobs/detail/` returns zero. **Both resolve to the same page** — HTTP
# 200 and an identical `<title>` on `162598/785832` — so `AD` below is
# unchanged and only the extraction widened. *The two forms are named
# rather than matched by `detail\w*`: a third form should make this
# adapter stop, not be swallowed silently.*
DETAIL = re.compile(r'href="/jobs/detail(?:urgent)?/(\d+)/(\d+)"')


# #1398 T5: what a `search` run must produce to count as working — the three keys were
# filled on every one of the 2 records this command emitted in the suite on 2026-12-04.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)

def _robots_gate(url, tag, exit_code=7):
    """Ask before fetching — per host and **per path**. Issues #100, #101.

    `verdict()` answers *is this host closed in one block*. **A site that
    refuses its ad path while leaving its root open passes that and refuses
    every advertisement** — `empleate.gob.hn` does exactly that, closing
    `/Vacantes/` to `User-agent: *` with `/` absent.

    It sits **inside the fetch function**, so every request is covered rather
    than the first one, and a refusal **stops the command** with exit 7 and the
    module's own words. **This adapter decides nothing about what a refusal
    means** — deciding is what turns a check into a decoration.
    """
    parts = urllib.parse.urlsplit(url)
    if not parts.netloc:
        return None
    a = robots_allowed(parts.netloc, full_path(parts))
    # **An unknown is not a refusal, and `not None` is `True` for both.**
    # Exit 7 says *the rules refuse this path*; exit 8 says *the rules could
    # not be read*. Flattening them tells a sweep that an editor closed a host
    # when nobody knows — and 24 hosts carry the empty-`202` signature that
    # produces exactly this state, so the miscount would be 24 refusals that
    # do not exist. **Dying in both cases stays right; what the dying process
    # declares does not.**
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", 8)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", exit_code)
    if a.get("requested_host") and a["host"] != a["requested_host"]:
        # **The tag, not a name copied with the function.** Twelve
        # adapters printed `[hellowork]` here, so a cross-host redirect on
        # `stepstone.de` or `hays.fr` announced itself as another board.
        print(f"[{tag}] robots.txt for {a['requested_host']} was read from "
              f"{a['host']} — a redirect crossed hosts. A platform that has "
              f"been renamed reaches an adapter this way before it reaches it "
              f"as a rename.", file=__import__("sys").stderr)
    return a



def note(msg):
    print(f"[jobbkk] {msg}", file=sys.stderr)


def get(path):
    _robots_gate(BASE + path if not path.startswith("http") else path, 'jobbkk')
    url = BASE + urllib.parse.quote(path, safe="/,.?=&")
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "text/html",
        # The pages are 1.2 MB; identity keeps the parse honest and the
        # measurement comparable.
        "Accept-Encoding": "identity"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            ctype = r.headers.get("Content-Type", "")
            body = decode_body(r.read(), r.headers)[0]
            if "text/html" not in ctype:
                die(f"{url}: Content-Type {ctype!r} — this board serves HTML. "
                    f"A different type means a different page.")
            return body
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        die(f"{url}: HTTP {exc.code}")
    except (urllib.error.URLError, OSError) as exc:
        die(f"{url}: {exc}")


def _unescape(page_html):
    return page_html.replace('\\"', '"').replace("\\\\", "\\")


def store(page_html):
    """`(results, suggestions, total)` — the three parts of the page's own
    `jobListReducer` store, which sit in this order in the flight payload:

        "storeName":"jobListReducer",…{"data":[…],"suggest":[…],"total":N,"currentPage":P

    **#219: the two lists are not the same thing, and the adapter read them
    as one.** On a keyword that matches nothing the board answers
    `data: []`, `total: 0` — and fills `suggest` with 25 recommendations,
    which were once emitted as results. *The filter had worked; the adapter
    emitted the padding.* `total` is the board's own count for the query, and
    it is the anchor this adapter prints beside its count.

    Anchored on the store's name, because four recommended records precede it
    and `"total"` alone is written five times on the page — one of them,
    104 938 on 2026-12-10, is the whole board's number of posts. All three are
    `None` when the store is not on the page as described — a shape change, to
    be said rather than read as empty.
    """
    text = _unescape(JOINT.sub("", page_html))
    i = text.find(STORE)
    m = re.compile(r'\{"data":(?=\[)').search(text, i) if i >= 0 else None
    if not m:
        return None, None, None
    results, at = _array(text, m.end())
    m = re.compile(r',"suggest":(?=\[)').match(text, at) if results is not None else None
    if not m:
        return None, None, None
    suggested, at = _array(text, m.end())
    m = re.compile(r',"total":(\d+)').match(text, at) if suggested is not None else None
    if not m:
        return None, None, None
    return results, suggested, int(m.group(1))


def _array(text, at):
    """The JSON array that starts at `at`, and where it ends."""
    try:
        rows, end = json.JSONDecoder(strict=False).raw_decode(text, at)
    except ValueError:
        return None, at
    # A value that reads `$35` or `$undefined` points elsewhere in the payload:
    # it is not the value, and its length is not the text's.
    return [{k: None if isinstance(v, str) and REF.fullmatch(v) else v
             for k, v in r.items()}
            for r in rows if isinstance(r, dict) and r.get("jobpost_id")], end


def card(r):
    job, comp = r.get("jobpost_id"), r.get("company_id")
    lo, hi = r.get("salary_start"), r.get("salary_end")
    withheld = str(r.get("salary_not_show") or "") == "1"
    return {
        "id": f"{comp}/{job}",
        "ledger_id": f"jobbkk:{comp}/{job}",
        "url": BASE + AD.format(company=comp, job=job),
        "title": r.get("position"),
        "company": r.get("company_name"),
        "company_id": comp,
        "province": r.get("province_name"),
        "district": r.get("district_name"),
        "location_text": r.get("location"),
        "latitude": r.get("gmap_la"),
        "longitude": r.get("gmap_lo"),
        "occupation": r.get("occupation_sub_name") or r.get("occupation_name"),
        "industry": r.get("business_name"),
        "job_format": r.get("job_format_type"),
        "employment_note": r.get("employment_type"),
        # `salary_start`/`salary_end` are 0 when the employer stated no
        # figure — a zero, not a null.
        #
        # **`salary_not_show == "1"` is the employer asking for the figure to
        # be hidden, and the payload sends it anyway**: 17 of the 18 ads
        # carrying that flag also carried an amount. This adapter withholds it.
        # The board's own display honours the flag; a plugin that published
        # what the site hides would be reading past a request, not reading a
        # public field.
        # **The unit travels with the number.** This board is single-country,
        # so the currency is knowable — and that is exactly why it was missing:
        # obvious to whoever wrote the adapter, absent from the row a ledger
        # keeps. *A number in an unknown unit is worse than a number absent,
        # because it compares* — `shared/plausible-and-false.md`, mechanism 1.
        "salary_currency_of_the_board": "THB",
        "salary_min": None if withheld else (lo or None),
        "salary_max": None if withheld else (hi or None),
        "salary_withheld": withheld,
        # **`created_at` is not the posting age.** Ads created in 2022 and
        # 2024 came back on page 1 of a 2026 search, refreshed the day before.
        # The age the site shows is `date_up` / `updated_at`; a scorer that
        # reads `created` as "posted" ages a live ad by four years.
        "created": (r.get("created_at") or "")[:10] or None,
        "refreshed": (r.get("updated_at") or "")[:10] or None,
        "date_label": r.get("date_up"),
        "welcomes_new_graduates": bool(r.get("is_new_graduated")),
        "open_to_disability": bool(r.get("is_disability")),
        "online": bool(r.get("is_online")),
        # The duties block, which is also what the ad page's JSON-LD carries.
        # `None` when the payload writes it as a reference, which is not followed.
        "duties_chars": None if r.get("detail") is None else len(r["detail"].strip()),
    }


def list_path(a, page):
    return LIST.format(page=page, keyword=a.keyword or "",
                       province=a.province, category=a.category)


def utc_today():
    return datetime.datetime.now(datetime.timezone.utc).date()


def cmd_search(a, today=None):
    today = today or utc_today()
    cut = (today - datetime.timedelta(days=a.max_age)).isoformat()
    old = again = 0
    seen, kept, previous, total, read = set(), 0, None, None, 0
    page = 1
    while True:
        html = get(list_path(a, page))
        if html is None:
            note(f"page {page} answered 404 — stopping.")
            break
        read += 1
        ids = [f"{c}/{j}" for c, j in DETAIL.findall(html)]
        if not ids and page == 1:
            # #181: the case that opened it — 1 239 956 bytes, 25 links in a
            # renamed form, «carried no result card», exit 0. Page 1 empty is
            # INDETERMINATE, with the size beside the zero; past page 1 it is
            # the end of the results, below.
            die(empty_first_page("jobbkk", html, "result card",
                                 what_asked=f"keywords {a.keyword!r}" if a.keyword else None), 6)
        if not ids:
            note(f"page {page} carried no result card — stopping. (The Thai "
                 f"'no position found' string is in every page's HTML as a "
                 f"hidden template, so the cards are what count.)")
            break
        if previous is not None and ids == previous:
            note(f"page {page} repeats page {page - 1} exactly — that is this "
                 f"board's end of results. It never 404s and never empties; "
                 f"page 5 000 would return these same {len(ids)} ads.")
            break
        previous = ids
        rows, suggested, stated = store(html)
        if rows is None:
            die(f"page {page}: {len(ids)} ad links, and this reader did not "
                f"find the `jobListReducer` store with its `data`, `suggest` "
                f"and `total` in the payload. The Next.js store has moved — "
                f"re-verify jobbkk.md before trusting anything from this "
                f"board.", 6)
        if page == 1:
            total = stated
            if not rows:
                # #219: the board's own list is empty and the page still
                # carries cards — its suggestions. They are not results and
                # they are not emitted. `total` says whether the zero is the
                # board's (0) or a reading fault (N > 0 with nothing listed).
                if stated == 0:
                    note(f"board states 0 result(s) for keywords {a.keyword!r}"
                         f"{' in ' + a.province if a.province else ''} — the "
                         f"{len(suggested)} card(s) on the page are the "
                         f"board's own suggestions (`suggest`), "
                         f"not results, and none is emitted. "
                         + stated_zero("the store's `total` is 0"))   # #2366
                    return
                die(f"page 1: the store's `data` is empty while the board states "
                    f"{stated!r} result(s) and the page carries "
                    f"{len(suggested)} suggestion card(s) in "
                    f"{len(html)} characters. **That is a reading fault, not "
                    f"a zero** — the results are somewhere this parser does "
                    f"not look.", 6)
        elif not rows and page * PAGE_SIZE - PAGE_SIZE < (stated or 0):
            # the board says this page has ads and serves none: skipped, said,
            # and the walk goes on — it is bounded by the board's own count
            note(f"page {page} lists no result while the board states "
                 f"{stated}, {PAGE_SIZE} a page — skipped, its ads are "
                 f"missing from this run.")
            page += 1
            if a.pages and page > a.pages:
                break
            time.sleep(a.delay)
            continue
        elif not rows:
            note(f"page {page} lists no result of its own — its "
                 f"{len(suggested)} card(s) are the board's suggestions, and "
                 f"none is emitted. That is the end of the results.")
            break
        for r in rows:
            c = card(r)
            if c["id"] in seen:
                again += 1
                continue
            seen.add(c["id"])
            if c["refreshed"] and c["refreshed"] < cut:
                old += 1
                continue
            print(json.dumps(c, ensure_ascii=False))
            kept += 1
            if a.limit and kept >= a.limit:
                note(f"{kept} emitted over {read} page(s), stopped at --limit; "
                     f"board states {total}. Set aside: {old} last refreshed "
                     f"more than {a.max_age} days ago.")
                return
        page += 1
        if a.pages and page > a.pages:
            break
        time.sleep(a.delay)
    if kept == 0 and not old:
        note(zero_note("jobbkk", what=a.keyword, where=a.province))
    # **The anchor of #181, from the board's own store.** `total` is the
    # board's count for the query; `kept` is what its pages served. The two
    # differ legitimately — the board stops paginating long before its total
    # (130 of 3 399 for `engineer`, 2026-09-08) — and the gap is printed,
    # never hidden.
    anchor = (f"board states {total}" if total is not None
              else "board states no total (marker not found)")
    short = (f" — {total - kept} short" if total is not None and kept < total
             else "")
    note(f"{kept} emitted over {read} page(s) read, {anchor}{short}. "
         f"Set aside: {old} last refreshed more than {a.max_age} days ago "
         f"(the card carries no closing date); {again} met again on a later "
         f"page.")


def cmd_ad(a):
    comp, _, job = a.id.partition("/")
    if not job:
        die("--id is <company_id>/<jobpost_id>, as the ledger stores it.")
    html = get(AD.format(company=comp, job=job))
    if html is None:
        die(f"{a.id}: 404 — the ad is gone.", 3)
    # One reader for every board's ld+json: tolerant of the quote style
    # on the script tag, and strict=False on the parse. Issue #76.
    posting = (postings(html) or [None])[-1]
    if posting is None:
        why = absent_reason(html)
        die(f"{a.id}: no JobPosting JSON-LD — {why.text} It was on 12 of 12 "
            f"ads on 2026-09-02, so re-verify jobbkk.md.",
            2 if why.our_fault else 3)
    closes = (posting.get("validThrough") or "")[:10]
    if closes and closes < utc_today().isoformat():
        die(f"{a.id}: closed on {closes} by its own `validThrough` — not emitted.", 3)
    addr = (one(posting.get("jobLocation")).get("address") or {})
    print(json.dumps({
        "id": a.id,
        "ledger_id": f"jobbkk:{a.id}",
        "url": BASE + AD.format(company=comp, job=job),
        "title": posting.get("title"),
        "company": one(posting.get("hiringOrganization")).get("name"),
        "employment_type": posting.get("employmentType"),
        "occupational_category": posting.get("occupationalCategory"),
        "posted": (posting.get("datePosted") or "")[:10] or None,
        # A date, but a distant one — 2026-12 to 2027-05 across the sample.
        # It is a listing expiry, not an application deadline.
        "expires": (posting.get("validThrough") or "")[:10] or None,
        "street": addr.get("streetAddress"),
        "district": addr.get("addressLocality"),
        "province": addr.get("addressRegion"),
        "postal_code": addr.get("postalCode"),
        # The duties block only — the rendered page carries several more
        # sections. 24 to 942 characters over 12 ads.
        "duties_chars": len(posting.get("description") or ""),
        "duties": posting.get("description") if a.with_text else None,
    }, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="read the result cards")
    s.add_argument("--keyword", required=True,
                   help="Thai or English, as typed on the site")
    s.add_argument("--province", default=ALL_PROVINCES,
                   help=f"Thai province name; default {ALL_PROVINCES} (all)")
    s.add_argument("--category", default=ALL_CATEGORIES,
                   help=f"Thai category name; default {ALL_CATEGORIES} (all)")
    s.add_argument("--limit", type=int)
    s.add_argument("--pages", type=int)
    s.add_argument("--delay", type=float, default=1.5)
    s.add_argument("--max-age", type=int, default=MAX_AGE, dest="max_age",
                   help=f"days since the board's last refresh of the ad (default {MAX_AGE})")
    s.set_defaults(func=cmd_search)

    d = sub.add_parser("ad", help="read one ad by id")
    d.add_argument("--id", required=True, help="<company_id>/<jobpost_id>")
    d.add_argument("--with-text", action="store_true", dest="with_text")
    d.set_defaults(func=cmd_ad)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
