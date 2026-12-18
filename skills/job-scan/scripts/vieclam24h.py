#!/usr/bin/env python3
"""Fetch Vietnamese ads from Vieclam24h — 110 fields per ad, and the adapter
reads sixteen of them on purpose.

One of Vietnam's largest boards. **No key, no cookie, no browser.** **The
site's search, `/tim-kiem-viec-lam-nhanh?q=…`, is refused to everyone
(`Disallow: /*?q`), so `search` sends none (#2458)**: every ad page carries its
record in the page's own `__NEXT_DATA__`, and
`robots.txt` — 356 bytes of `text/plain` — declares a sitemap index whose job
files hold **17 089 ad URLs**.

  GET /file/sitemap/sitemap-index.xml → the sitemap families; `job-*` names
      cdn1.vieclam24h.vn/file/sitemap/job/tintuyendung-N.xml, 5 000 ads each
      (cdn1's own robots.txt answers 403: no rules read, certain False, #283)
  GET /<category>/<slug>c<c>p<p>id<id>.html
      → one ad; `props.initialState.api.jobDetailHiddenContact.data`, 110 keys

THE RECORD CARRIES OTHER PEOPLE'S CONTACT DETAILS, ON EVERY AD. Measured on 90
ads, 2026-09-02:

    employer_info    present on 90 of 90   (43 keys, incl. the board's own
                                            account manager, named)
    contact_name     filled  on 90 of 90
    contact_email    filled
    contact_phone    filled
    contact_address  filled

These are a named recruiter's direct details and a named salesperson's, not
job data. **A pipeline ledger is a file on somebody's disk that gets pasted
into issues and backed up**, and none of that belongs in it.

**So this card is an allow-list, not a deny-list.** It names the sixteen fields
it emits and copies nothing else, which means a field added to the payload
tomorrow cannot leak through it. Dropping `employer_info` by name would have
left `contact_email` behind — the deny-list was tried first, on paper, and it
missed four fields out of five.

**Nothing is lost.** Applying goes through the ad URL, where the employer
publishes what it chose to publish, to a person who is applying.

COUNT THE SALARY ON VALUES. `salary_min` and `salary_max` are present as keys
on **90 of 90** and carry a real figure on **89** — 98.9%, not 100%. The
difference is one ad, and the habit is the point: on this repository's other
boards the same slip has been worth 80 points.

A BARE `curl` IS REFUSED AND AN ORDINARY BROWSER IS NOT. The ad page answers
**403** to a plain request and **200** to the same URL with an ordinary
`Accept`/`Accept-Language` pair. It is header sniffing rather than a bot wall
— nothing in `robots.txt` refuses this — so the script sends what a browser
sends and nothing more.

Verified against the live site on **2026-09-02**.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _zero import zero_note

from _sitemap import locs as sitemap_locs

from _robots import verdict as robots_verdict
from _robots import allowed as robots_allowed, full_path

BASE = "https://vieclam24h.vn"
from _ua import UA
from _withheld import present, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target
NEXT = re.compile(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)

# #1089 / #2458: what a `search` run must produce to count as working — measured LIVE on
# 2026-12-18 08:16:36–08:17:21Z (see the card): title, url, ledger_id filled on 5 of 5.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}

# **The allow-list.** Every field the card may carry, and nothing else is
# copied out of the payload. See the header: the record holds a named
# recruiter's phone, email and address, and the board's own account manager.
KEEP = ("id", "title", "title_slug", "salary_min", "salary_max", "salary_unit",
        "vacancy_quantity", "experience_range", "degree_requirement",
        "working_method", "province_ids", "updated_at", "resume_apply_expired",
        "total_views", "is_verified", "employer_id")


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vieclam24h] {msg}", file=sys.stderr)


def get(path):
    """Fetch one path, **after asking about that path**.

    **This asked `verdict()` and nothing else, and `verdict()` answers a
    different question.** `vieclam24h.vn` sweeps — no `Disallow: /` — so the
    host-level check said go, every time. But the file closes `/*?q` to
    `User-agent: *`, and `cmd_search` fetches
    `/tim-kiem-viec-lam-nhanh?q=<terms>&page=<n>` — **the adapter's main loop
    was the refused path.**

    Nothing could have surfaced it: the host answers 200, the sweep verdict is
    true, and the comment below asserted *"robots.txt permits this path"* on
    the one path it does not permit. **A claim of compliance is not a check**,
    and this file carried the claim for as long as it carried the defect.

    Issues #101 and #156.
    """
    url = path if path.startswith("http") else BASE + path
    parts = urllib.parse.urlsplit(url)
    if parts.netloc:
        a = robots_allowed(parts.netloc, full_path(parts))
        # **This tested `is False` and FETCHED on `None`.** An unreadable
        # rules file is not a permission — that is #118, decided inside the
        # module and reintroduced here at the call site, where it is the
        # dangerous direction: the request goes out and nothing records that
        # nobody knew.
        if a["allowed"] is None:
            die(f"{url}: {a['reason']}", 8)
        if a["allowed"] is False:
            die(f"{url}: {a['reason']}", 7)
    # #2458, measured 2026-12-18 08:15–08:17Z: the SAME advert answered 403 to this
    # script, which then sent a browser's `Accept`/`Accept-Language` pair, and 200
    # to `bin/fetch-body.py`, which sends our declared `User-Agent` alone. The pair
    # was needed on 2026-09-02 and is refused today: the script now sends what the
    # canonical client sends, and nothing that looks like a browser.
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=45) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        if e.code == 403:
            die(f"{url}: HTTP 403 to our declared client. On 2026-12-18 this host served "
                f"the same advert to `User-Agent` alone; a refusal now means its filter "
                f"moved again. Nothing else is tried.", 5)
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {e}")


def payload(html, where):
    m = NEXT.search(html)
    if not m:
        die(f"{where}: no __NEXT_DATA__ — the page shape changed.")
    try:
        return json.loads(m.group(1))
    except ValueError as e:
        die(f"{where}: __NEXT_DATA__ did not parse ({e}).")


# #1321: the allow-list never copies the payload's contact block, and the record SAYS
# what that block filled — the four fields the 90-ad measurement of 2026-09-02 names.
CONTACT_WITHHELD = {
    "contact:name": [("contact_name",)],
    "contact:e-mail": [("contact_email",)],
    "contact:telephone": [("contact_phone",)],
    "contact:address": [("contact_address",)],
    # The employer's own block repeats a contact name and an address, and sometimes a
    # fax. Measured on 3 ad pages on 2026-12-06: `contact_name`, `contact_address` and
    # `address` filled on 3, `fax` on 1; `support_info` was a list of integers, not a
    # person. None of it is in KEEP, so none of it was ever copied.
    "employer:name": [("employer_info", "contact_name")],
    "employer:address": [("employer_info", "contact_address"), ("employer_info", "address")],
    "employer:fax": [("employer_info", "fax")],
}


def card(item):
    """Only what KEEP names. Never a copy of the record."""
    out = {k: item.get(k) for k in KEEP}
    ident = out.get("id")
    slug = out.get("title_slug")
    out["ledger_id"] = f"vieclam24h:{ident}"
    # The sitemap writes `/<category>/<slug>id<id>.html`, and the listing
    # carries no category — but the category segment turns out to be optional:
    # `/ke-toan-ban-hangid200897251.html` answers 200 without redirecting.
    # Checked 2026-09-02, which is why this builds the short form rather than
    # spending a request to learn the category.
    out["url"] = (f"{BASE}/{slug}id{ident}.html" if slug else None)
    # Values, not keys: the pair is present on every ad and filled on almost
    # every one.
    # **The unit travels with the number.** Vieclam24h is Vietnamese and
    # quotes VND; the currency is knowable, which is exactly why it was
    # missing — obvious to whoever wrote the adapter, absent from the row a
    # ledger keeps. *A number in an unknown unit is worse than a number
    # absent, because it compares* (`shared/plausible-and-false.md`, 1).
    out["salary_currency_of_the_board"] = "VND"
    out["salary_stated"] = bool((out.get("salary_min") or 0) > 0)
    held = present(item, CONTACT_WITHHELD)
    if held:
        out["withheld_fields"] = held
        if withheld_a_contact(held):
            out["contacts_withheld"] = True
    return out


def ad_urls(files=None, delay=1.0):
    """Every advert address the job sitemaps name — the route the rules leave open.

    `robots.txt` declares `/file/sitemap/sitemap-index.xml`; its `job-*` family names
    `tintuyendung-N.xml` files on `cdn1.vieclam24h.vn`, each up to 5 000 advert pages.
    Returns (urls, files read, files declared)."""
    code, idx = get("/file/sitemap/sitemap-index.xml")
    if code != 200:
        die(f"sitemap index: HTTP {code}")
    jobs = [f for f in sitemap_locs(idx) if "/job-" in f]
    if not jobs:
        die("the sitemap index names no `job-*` file — the index changed; a "
            "misreading, not an empty board.", 6)
    subs = []
    for f in jobs:
        code, body = get(f)
        if code != 200:
            die(f"{f}: HTTP {code}", 6)
        subs += sitemap_locs(body)
    todo = subs[:files] if files else subs
    urls, seen = [], set()
    for sub in todo:
        time.sleep(delay)
        code, body = get(sub)
        if code != 200:
            die(f"{sub}: HTTP {code}", 6)
        for u in sitemap_locs(body):
            if "?" in u or u in seen:
                continue
            seen.add(u)
            urls.append(u)
    return urls, len(todo), len(subs)


def read_ad(url):
    """(code, the advert's payload or None)."""
    code, html = get(url)
    if code != 200:
        return code, None
    d = payload(html, url)
    try:
        return code, d["props"]["initialState"]["api"]["jobDetailHiddenContact"]["data"]
    except KeyError:
        die("the ad payload moved — `jobDetailHiddenContact` is not where it "
            "was.")


def cmd_search(a):
    """#2458: **`/*?q` is refused to everyone, so no search is sent** — not the
    site's search page, not a rebuilt one. The adverts come from the job
    sitemaps, each read on its own page; `--keyword` filters the titles read,
    here, and is never sent to the site."""
    v = robots_verdict("vieclam24h.vn")
    if not v["sweep"]:
        die(f"vieclam24h.vn: {v['reason']}", 8 if v["sweep"] is None else 7)
    urls, n_read, n_declared = ad_urls(a.files, a.delay)
    want = (a.keyword or "").casefold().strip()
    kept, asked, gone = 0, 0, 0
    for u in urls[:a.max_ads] if a.max_ads else urls:
        if a.limit and kept >= a.limit:
            break
        time.sleep(a.delay)
        asked += 1
        code, job = read_ad(u)
        if job is None:
            if code in (404, 410):
                gone += 1
                continue
            note(f"{u}: HTTP {code} — stopped here.")
            break
        if want and want not in (job.get("title") or "").casefold():
            continue
        c = card(job)
        c["url"] = u
        print(json.dumps(c, ensure_ascii=False))
        kept += 1
    if kept == 0:
        note(zero_note("vieclam24h", what=a.keyword))
    note(f"{len(urls)} ad URL(s) in {n_read} of the {n_declared} job sitemap file(s); "
         f"{asked} advert page(s) read, {gone} gone (404/410), {kept} kept"
         + (f" whose title holds «{a.keyword}»" if want else "")
         + ". The sitemap's <lastmod> is one rebuild stamp, so the order is the file's, not the date's.")
    note("the card carries the sixteen fields named in KEEP and copies "
         "nothing else: the payload also holds a named recruiter's phone, "
         "email and address, and the board's own account manager. A field "
         "that is never read cannot leak.")
    if asked and kept == 0 and not want:
        sys.exit(2)


def cmd_ad(a):
    v = robots_verdict("vieclam24h.vn")
    if not v["sweep"]:
        die(f"vieclam24h.vn: {v['reason']}", 8 if v["sweep"] is None else 7)
    code, job = read_ad(a.url)
    if job is None:
        die(f"{a.url}: HTTP {code}", 3)
    c = card(job)
    c["url"] = a.url
    # The description is job data and is kept; the contact block is not.
    if a.with_text:
        c["description"] = job.get("description")
        c["job_requirement"] = job.get("job_requirement")
        c["benefit"] = job.get("benefit")
    c["description_chars"] = len(job.get("description") or "")
    print(json.dumps(c, ensure_ascii=False))


def cmd_sitemap(a):
    v = robots_verdict("vieclam24h.vn")
    if not v["sweep"]:
        die(f"vieclam24h.vn: {v['reason']}", 8 if v["sweep"] is None else 7)
    urls, n_read, n_declared = ad_urls(a.files, a.delay)
    note(f"{len(urls)} ad URL(s) in {n_read} of the {n_declared} job sitemap file(s). The index also "
         f"declares occupation, province and district families, which are "
         f"search landing pages rather than ads — count the job files only.")
    for u in urls[:a.limit] if a.limit else urls:
        m = re.search(r"id(\d+)\.html$", u)
        print(json.dumps({"id": int(m.group(1)) if m else None, "url": u},
                         ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="adverts from the job sitemaps, each read on its own page (#2458: the site's search is refused to everyone)")
    s.add_argument("--keyword", help="kept if the title holds it — filtered here, never sent to the site")
    s.add_argument("--limit", type=int, default=30, help="adverts kept (default 30)")
    s.add_argument("--max-ads", type=int, default=300, dest="max_ads", help="advert pages read at most (default 300)")
    s.add_argument("--files", type=int, help="read only the first N tintuyendung files (5 000 addresses each)")
    s.add_argument("--delay", type=float, default=1.5)
    s.set_defaults(func=cmd_search)

    d = sub.add_parser("ad", help="read one ad by URL")
    d.add_argument("--url", required=True)
    d.add_argument("--with-text", action="store_true", dest="with_text")
    d.set_defaults(func=cmd_ad)

    m = sub.add_parser("sitemap", help="every ad URL, from the job sitemaps")
    m.add_argument("--limit", type=int)
    m.add_argument("--delay", type=float, default=1.0)
    m.add_argument("--files", type=int, help="read only the first N tintuyendung files")
    m.set_defaults(func=cmd_sitemap)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
