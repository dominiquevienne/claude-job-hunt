#!/usr/bin/env python3
"""Fetch Ivorian ads from JobIvoire — by pagination, because its sitemap lies.

Côte d'Ivoire's job board. `robots.txt` is two lines and closes nothing:
`User-agent: *` and a bare `Disallow:`. **It declares no sitemap**, and the one
that exists should not be used.

  GET /job?page=<n>          → 12 advertisement links; 324 pages
  GET /job/<slug>            → one advertisement, with a clean `JobPosting`
  (it was /job/details/<slug> until 2026-09-08; both forms are read, one is built)

**THE SITEMAP IS A TRAP, AND THAT IS WHY THIS PAGINATES.** Measured
2026-09-03:

    /sitemap.xml     311 <loc>, of which 227 under /job/details/
                     newest lastmod  2026-07-28
    /job?page=N      324 pages: 323 x 12 + 8 = 3 884 advertisements

**The sitemap holds 227 of 3 884 — six per cent — and its freshest entry is
five weeks old**, while the listing publishes twelve advertisements dated
today. An adapter written on it would miss **94% of the board and never meet
an error**: 200s all the way, a plausible count, nothing to catch.

**Emploitic, next door in Algeria, is the opposite case** — its sitemap is
declared in `robots.txt` and current to the minute, and `emploitic.py` uses it.
**Two neighbouring boards, two opposite routes, each measured.** Carrying the
habit of one to the other is the only real risk in this pair.

PAGINATION, CHECKED RATHER THAN ASSUMED. Pages 1, 2, 200 and 324 were read and
compared: 12, 12, 12 and 8 links, **zero overlap between any pair**, and page
325 returns none. `323 x 12 + 8 = 3 884` exactly.

**THE LISTING'S OWN `ld+json` DOES NOT PARSE, AND THE ADVERTISEMENT'S DOES.**
The listing carries one block naming twelve `JobPosting`s, and it is invalid
JSON: a title reads `d\\&#039;Atelier` — a backslash before an HTML entity,
which is not an escape. `json.loads` refuses it with or without `strict=False`.

**So this reads the advertisement links out of the markup and the fields off
each advertisement page**, where the block is well formed. `_ldjson`'s
`absent_reason()` reports the listing block as `unparseable` with
`our_fault=True`, which is correct and is why nothing here silently returns
zero: **a page that says `JobPosting` and yields none has been misread.**

Verified against the live site on **2026-09-03**.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import absent_reason, label, one, postings
from _robots import allowed as robots_allowed, full_path
from _ua import UA
from _zero import empty_first_page, zero_note
import _gated  # #1607: redirects follow only where the rules allow the target

BASE = "https://www.jobivoire.ci"
# **The listing is `/jobs`, plural.** `/job` answered 404 «&nbsp;Page
# introuvable&nbsp;» on 2026-09-08 while the site itself answered 200 with
# twelve advertisement links on its front page — *the board did not go quiet,
# one path moved.*
LIST = BASE + "/jobs"
PER_PAGE = 12
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# **Two forms, both named.** The advertisements were at `/job/details/<id>`
# and are at `/job/<id>` on 2026-09-08. *Naming them rather than loosening to
# `/job/.*` keeps a third form stopping this adapter instead of being
# swallowed*, and `/jobs` cannot match because the literal requires `/job/`.
AD_LINK = re.compile(r"/job/(?:details/)?([A-Za-z0-9_-]+)")


# #1398 T5: what a `search` run must produce to count as working — measured LIVE on 2026-12-07
# 06:44Z, after #1453: title, url, ledger_id filled on every one of the 20 records of page one
# (10 read from the JobPosting, 10 from the page itself).
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def ad_url(slug):
    """The advertisement address, in ONE place.

    **It was built inline at three call sites** and the board moved
    `/job/details/<id>` to `/job/<id>` on 2026-09-08, so the repair had to be
    made three times or not at all. *A correction that is per-call-site and
    whose datum is central needs the two tied together in the same turn —
    otherwise the second occurrence is found by re-reading, which is how the
    first one survived.* `tests/test_core.py` asserts no call site rebuilds it.
    """
    return f"{BASE}/job/{slug}"


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobivoire] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)


def get(url):
    gate(url)
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fr-CI,fr;q=0.9",
    })
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {e}")


def slugs_on(page_html):
    """Advertisement slugs, in order, from the markup.

    **Not from the block.** The listing's `ld+json` is invalid JSON and
    carries no per-advertisement URL even when repaired — three `url` fields
    for twelve postings, and none of them an advertisement.
    """
    out = []
    for slug in AD_LINK.findall(page_html):
        if slug not in out:
            out.append(slug)
    return out


PLACEHOLDER_EMPLOYER = "Employeur via JobIvoire.ci"
ENTITY = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);")


def unescape_fully(value):
    """The description arrives with its entities escaped twice.

    `Détails de l&#039;offre` reaches the field as text, so one pass leaves
    `&#039;` in the ledger. Runs to a fixed point rather than a fixed count,
    so a value legitimately holding `&amp;amp;` is not over-decoded — the same
    shape as `employtt.py`.
    """
    for _ in range(3):
        if not ENTITY.search(value or ""):
            break
        after = html.unescape(value)
        if after == value:
            break
        value = after
    return value


def card(slug, posting):
    addr = one(one(posting.get("jobLocation")).get("address"))
    company = label(posting.get("hiringOrganization"))
    desc = unescape_fully(posting.get("description") or "")
    return {
        "id": slug,
        "ledger_id": f"jobivoire:{slug}",
        "url": ad_url(slug),
        "title": posting.get("title"),
        # **The employer is never named here.** `hiringOrganization.name` is
        # the board's own placeholder on 12 of 12 sampled, with `sameAs`
        # pointing at the board. **The real employer appears inside the
        # description text**, so this is emitted under a name that says what
        # it holds rather than as a company.
        "company": None if company == PLACEHOLDER_EMPLOYER else company,
        "company_field_is_the_board_placeholder":
            company == PLACEHOLDER_EMPLOYER,
        "location_text": addr.get("addressLocality") or addr.get(
            "addressRegion"),
        "country": addr.get("addressCountry"),
        "employment_type": posting.get("employmentType"),
        "posted": posting.get("datePosted"),
        "valid_through": posting.get("validThrough"),
        # A teaser, not the advertisement: 158 characters on the one
        # measured, and 0 of 12 over 200. The page carries more.
        "description_chars": len(desc),
        "description_is_a_teaser": len(desc) < 400,
        "structured_data": True,
    }


# **#1453, measured 2026-12-07: half the live adverts carry no JobPosting.** 10 of the 20
# on listing page one answer 200, open (an <h1>, four «postuler», no expiry wording) and
# hold no ld+json block at all. They were read as GONE (exit 3), and the first one stopped
# the whole sweep. The page itself carries the advert: the <h1> is the title (equal to the
# JobPosting's `title` on a page that has both), and a <dl> of <dt>/<dd> pairs gives
# «Contrat», «Lieu» (equal to `addressLocality`), «Secteur», «Niveau», «Date limite».
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
DT_DD_RE = re.compile(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", re.S)


def text(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


def page_card(slug, page):
    """The advert read from its own page when it carries no JobPosting — or None
    when the page has no title either, which is then not an advert we can read."""
    h = H1_RE.search(page or "")
    title = text(h.group(1)) if h else ""
    if not title:
        return None
    facts = {text(k): text(v) for k, v in DT_DD_RE.findall(page)}
    return {
        "id": slug,
        "ledger_id": f"jobivoire:{slug}",
        "url": ad_url(slug),
        "title": title,
        "company": None,
        "company_field_is_the_board_placeholder": None,
        "location_text": facts.get("Lieu") or None,
        "country": None,
        "employment_type": None,
        # The board's own words, never mapped onto a schema.org value.
        "contract_text": facts.get("Contrat") or None,
        "posted": None,
        "valid_through": None,
        "deadline_text": facts.get("Date limite") or None,
        "description_chars": None,
        "description_is_a_teaser": None,
        "structured_data": False,
    }


def read_ad(slug, with_text=False):
    url = ad_url(slug)
    code, page = get(url)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_GONE)
    found = postings(page)
    if not found:
        why = absent_reason(page)
        if not why.our_fault:
            row = page_card(slug, page)
            if row:
                return row
        die(f"{url}: {why.text}",
            EXIT_BROKEN if why.our_fault else EXIT_GONE)
    row = card(slug, found[0])
    if with_text:
        row["description"] = unescape_fully(found[0].get("description") or "")
    return row


def _no_block_note(plain):
    if plain:
        note(f"{plain} of them carried no JobPosting and were read from the page itself "
             f"(the <h1> and the Contrat/Lieu/Date limite list): `structured_data: false`, "
             f"no posting date, no employment type (#1453).")


def cmd_search(a):
    seen, kept, previous = [], 0, None
    plain = 0
    page = a.page
    while True:
        code, html = get(f"{LIST}?page={page}")
        if code != 200:
            note(f"page {page}: HTTP {code} — stopping.")
            break
        found = slugs_on(html)
        if not found and page == a.page:
            # #181: the first page asked for, empty, is not «the end of the
            # listing» — it is INDETERMINATE, with the size beside the zero.
            die(empty_first_page("jobivoire", html, "advertisement link",
                                 where=f"page {page}"), 6)
        if not found:
            note(f"page {page} carried no advertisement link — that is the "
                 f"end of the listing. Page 325 does the same, which is how "
                 f"the total was checked.")
            break
        # **The check that matters on any paginated board**: a page that
        # repeats the previous one has not advanced, whatever it answered.
        # Measured clean here — pages 1, 2, 200 and 324 share nothing — so a
        # repeat means the mechanism changed, not that the board is small.
        if previous is not None and set(found) & set(previous):
            overlap = len(set(found) & set(previous))
            note(f"page {page} repeats {overlap} of page {page - 1}'s "
                 f"{len(previous)} links — the pagination stopped advancing. "
                 f"{kept} advertisement(s) so far and they are good.")
            sys.exit(EXIT_PARTIAL)
        previous = found
        for slug in found:
            if slug in seen:
                continue
            seen.append(slug)
            if a.urls_only:
                print(json.dumps({"url": ad_url(slug)},
                                 ensure_ascii=False))
            else:
                row = read_ad(slug, a.with_text)
                plain += row.get("structured_data") is False
                print(json.dumps(row, ensure_ascii=False))
                time.sleep(a.delay)
            kept += 1
            if a.limit and kept >= a.limit:
                note(f"{kept} advertisement(s) over {page - a.page + 1} "
                     f"page(s) of {PER_PAGE}.")
                _no_block_note(plain)
                return
        if a.pages and page - a.page + 1 >= a.pages:
            break
        page += 1
    if kept == 0:
        note(zero_note("jobivoire"))
        return
    _no_block_note(plain)
    note(f"{kept} advertisement(s) over {page - a.page + 1} page(s). **The "
         f"sitemap is not the route here**: it holds 227 advertisements with "
         f"a newest `lastmod` of 2026-07-28, against 3 884 on the listing — "
         f"94% missed, with no error anywhere.")


def cmd_ad(a):
    slug = a.slug or (a.url or "").rstrip("/").rsplit("/", 1)[-1]
    if not slug:
        die("give --slug or --url")
    print(json.dumps(read_ad(slug, a.with_text), ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="paginate the listing")
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--pages", type=int)
    s.add_argument("--limit", type=int)
    s.add_argument("--delay", type=float, default=0.8)
    s.add_argument("--urls-only", action="store_true", dest="urls_only",
                   help="one request per page instead of one per ad")
    s.add_argument("--with-text", action="store_true", dest="with_text")
    s.set_defaults(func=cmd_search)

    d = sub.add_parser("ad", help="read one advertisement")
    d.add_argument("--slug")
    d.add_argument("--url")
    d.add_argument("--with-text", action="store_true", dest="with_text")
    d.set_defaults(func=cmd_ad)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
