#!/usr/bin/env python3
"""Read persigo.ch, a Swiss staffing agency's board.

An AGENCY board, like michaelpage.md and fachkraft.md: `hiringOrganization` is
Persigo AG on every ad and **the client employer is never named**.

**Rebuilt on 2026-12-07 (#1391).** The site moved from TYPO3 to Nuxt; the old
`listitem` cards are gone and the listing now serves **ten ads per page** —
`/stelle-finden/?page=N`, 850 ads stated on the day, so 85 requests paced at
the host's `Crawl-delay: 1`. Every page carries its ads, the stated `Total` and
— new — each ad's publication date, in the `__NUXT_DATA__` payload. The ad page
carries no `ld+json` block any more; its `JobPosting` lives in the same payload
as `GoogleJob`, with a `validThrough` the old site never had.

**No key, no cookie, no browser.**

Usage:
  persigo.py list  [--search monteur] [--place Luzern] [--type Fest]
                   [--with-detail] [--max-pages N]
  persigo.py ad    --token 00G6LE
  persigo.py check --token 00G6LE
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re

from _decode import decode_body
from _ldjson import one, postings
import sys
import urllib.error
import urllib.parse
import urllib.request

from _pace import Pace
from _robots import allowed as robots_allowed, full_path

from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
HOST = "www.persigo.ch"
LIST = f"https://{HOST}/stelle-finden/"
# The ad URL the site links to since 2026-12. The old form,
# /stelle-finden/stelle/<token>/, still serves the same page (measured
# 2026-12-07), so ledger rows written before keep resolving.
AD = f"https://{HOST}/stelle/{{token}}"
# A ceiling on pages, never a target: the loop stops on the stated Total or on
# an empty page. 850 ads at 10 a page is 85; this leaves room for growth
# without letting a page that never stops repeating run away.
MAX_PAGES = 400

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "published"),
                "sweep": ("list",)}

_PACE = Pace(HOST)


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def _robots_gate(url, tag, exit_code=7):
    """Ask per tenant and per path before fetching. Issues #100 and #101.

    **On a tenant platform the rules file is the employer's, not the vendor's**
    — two Teamtailor tenants declared opposite things while this repository
    recorded the permissive one as platform policy (#73). `icims` and `taleez`
    have asked per tenant for weeks; this adapter did not.

    **And it asks about the path.** `verdict()` answers *is this host closed in
    one block*; a careers site that refuses its ad path while leaving its root
    open passes that check and refuses every advertisement.

    A refusal **stops the command** with exit 7 and the module's own words —
    nothing here decides what a refusal means.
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
        print(f"[{tag}] robots.txt for {a['requested_host']} was read from "
              f"{a['host']} — a redirect crossed hosts, and a platform that "
              f"has been renamed reaches us this way before it reaches us as "
              f"a rename.", file=sys.stderr)
    return a



def get(url):
    _robots_gate(url, "persigo")
    _PACE.wait()   # the host writes Crawl-delay: 1; nothing of ours on top
    try:
        r = _gated.urlopen(
            urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90)
        return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001 - network shape varies by platform
        die(f"could not reach www.persigo.ch: {e}")


def to_text(markup):
    markup = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", markup or "")
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", htmlmod.unescape(markup)).strip()


# ------------------------------------------------------------ the payload --
#
# Nuxt serialises its state with `devalue`: one flat JSON array whose
# containers hold INDICES into that array, never values. Reading it as plain
# JSON gives integers where the strings should be.

_WRAPPERS = ("Reactive", "ShallowReactive", "Ref", "ShallowRef",
             "EmptyRef", "EmptyShallowRef")
_NUXT = re.compile(r'<script[^>]*\bid="__NUXT_DATA__"[^>]*>(.*?)</script>', re.S)


def nuxt_state(body):
    """The hydrated Nuxt payload, or None when the page carries none."""
    m = _NUXT.search(body or "")
    if not m:
        return None
    try:
        flat = json.loads(m.group(1))
    except ValueError:
        return None
    if not isinstance(flat, list) or not flat:
        return None
    memo = {}

    def at(i):
        # Negative indices are devalue's constants (undefined, NaN, ...).
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(flat):
            return None
        if i in memo:
            return memo[i]
        v = flat[i]
        if isinstance(v, list):
            if v and isinstance(v[0], str) and v[0] in _WRAPPERS:
                out = at(v[1]) if len(v) > 1 else None
            elif v and isinstance(v[0], str) and v[0] == "Date":
                out = v[1] if len(v) > 1 else None
            elif v and isinstance(v[0], str) and v[0] in ("Set", "Map", "RegExp",
                                                          "BigInt", "null"):
                out = None
            else:
                memo[i] = out = []
                out.extend(at(x) for x in v)
        elif isinstance(v, dict):
            memo[i] = out = {}
            out.update({k: at(x) for k, x in v.items()})
        else:
            out = v
        memo[i] = out
        return out

    return at(0)


def listing(body):
    """(ads, stated total) from one listing page, or (None, None) when the
    page carries no job listing at all — a page-shape change."""
    data = (nuxt_state(body) or {}).get("data") or {}
    for key, v in data.items():
        if key.startswith("jobs-") and isinstance(v, dict) \
                and isinstance(v.get("Jobs"), list):
            total = v.get("Total")
            return v["Jobs"], total if isinstance(total, int) else None
    return None, None


def job_posting(body):
    """The ad's JobPosting: the Nuxt payload's `GoogleJob`, or an ld+json
    block should the site bring one back."""
    found = []

    def walk(v, depth=0):
        if depth > 8 or found:
            return
        if isinstance(v, dict):
            g = v.get("GoogleJob")
            if isinstance(g, dict) and g.get("title"):
                found.append(g)
                return
            for x in v.values():
                walk(x, depth + 1)
        elif isinstance(v, list):
            for x in v:
                walk(x, depth + 1)

    walk(nuxt_state(body))
    if found:
        return found[0]
    # One reader for every board's ld+json. Issue #76.
    return next(iter(postings(body)), None)


def cards(jobs):
    """Each listed ad gives: token, title, region, sector, contract, date."""
    out = []
    for j in jobs or ():
        if not isinstance(j, dict) or not j.get("RefCode"):
            continue
        out.append({"token": str(j["RefCode"]),
                    "title": (j.get("JobTitle") or "").strip() or None,
                    "location": j.get("Region") or None,
                    "sector": j.get("Sector") or None,
                    "contract": j.get("ContractTypes") or None,
                    "published": j.get("Published") or None})
    return out


def _address(posting):
    return (one((posting or {}).get("jobLocation")) or {}).get("address") or {}


def row(c, posting=None):
    out = {
        "id": c["token"],
        "ledger_id": f"persigo:{c['token']}",
        "url": AD.format(token=c["token"]),
        "title": c.get("title"),
        # The agency, never the client. The employer is not named on this board.
        "company": None,
        "employer_named": False,
        "agency": "Persigo AG",
        "provider": "persigo",
        # Since 2026-12 the listing names a REGION (Nidwalden, Zentralschweiz),
        # not a town; the town is on the ad, read by --with-detail.
        "location": c.get("location"),
        "sector": c.get("sector"),
        "contract": c.get("contract"),
        "published": c.get("published"),
    }
    if posting is not None:
        addr = _address(posting)
        out["town"] = addr.get("addressLocality")
        out["region"] = addr.get("addressRegion")
        out["valid_through"] = posting.get("validThrough")
        out["description"] = to_text(posting.get("description"))
    return out


# ---------------------------------------------------------------- commands --

def cmd_list(a):
    rows, total, page = [], None, 0
    seen = set()
    while page < a.max_pages:
        page += 1
        url = LIST if page == 1 else f"{LIST}?page={page}"
        status, body = get(url)
        if status != 200:
            if page == 1:
                die(f"persigo answered HTTP {status} on the job list", code=4)
            # A later page failing leaves a SHORT read, said below — never a
            # silent one.
            print(f"[persigo] page {page} answered HTTP {status}; stopping",
                  file=sys.stderr)
            break
        jobs, stated = listing(body)
        if jobs is None:
            if page == 1:
                die("persigo served the job list with no `jobs-` entry in its "
                    "__NUXT_DATA__ payload. That is a page-shape change, not an "
                    "empty board — report it with the board-request skill.",
                    code=5)
            print(f"[persigo] page {page} carried no job listing; stopping",
                  file=sys.stderr)
            break
        total = stated if stated is not None else total
        fresh = [c for c in cards(jobs) if c["token"] not in seen]
        # A page that repeats only ads already read is the end, whatever it
        # says: a site that serves its last page for any page number past the
        # end would otherwise loop to the ceiling.
        if not fresh:
            break
        for c in fresh:
            seen.add(c["token"])
        rows.extend(fresh)
        if total is not None and len(rows) >= total:
            break
    if not rows:
        die("persigo stated a job list but no ad in it carried a RefCode — "
            "a page-shape change; report it with the board-request skill.",
            code=5)
    kept = 0
    for c in rows:
        hay = " ".join(str(c.get(k) or "") for k in
                       ("title", "sector")).lower()
        if a.search and a.search.lower() not in hay:
            continue
        if a.place and a.place.lower() not in (c.get("location") or "").lower():
            continue
        if a.type and a.type.lower() not in (c.get("contract") or "").lower():
            continue
        posting = None
        if a.with_detail:
            st, b = get(AD.format(token=c["token"]))
            posting = job_posting(b) if st == 200 else None
        print(json.dumps(row(c, posting), ensure_ascii=False))
        kept += 1
    note = f"[persigo] {kept} emitted, {len(rows)} read over {page} page(s)"
    if total is not None:
        note += f", board states {total}"
        note += (" (complete)" if len(rows) >= total
                 else f" — {total - len(rows)} short")
    print(note, file=sys.stderr)
    if (a.search or a.place or a.type) and not kept:
        print(f"[persigo] the board is not empty — all {len(rows)} ads were "
              f"filtered out.", file=sys.stderr)


def cmd_ad(a):
    status, body = get(AD.format(token=a.token))
    if status == 404:
        die(f"no ad {a.token} on persigo (HTTP 404) — it was filled or pulled. "
            f"Record it as discarded.", code=3)
    if status != 200:
        die(f"persigo answered HTTP {status} for {a.token}", code=4)
    j = job_posting(body)
    if not j:
        die(f"ad {a.token} answered 200 but carries no JobPosting (neither "
            f"GoogleJob in __NUXT_DATA__ nor ld+json). That is a page-shape "
            f"change, not a dead ad — report it with the board-request skill "
            f"rather than treating it as closed.", code=5)
    addr = _address(j)
    print(json.dumps({
        "id": a.token,
        "ledger_id": f"persigo:{a.token}",
        "url": AD.format(token=a.token),
        "title": j.get("title"),
        "company": None, "employer_named": False, "agency": "Persigo AG",
        "provider": "persigo",
        "town": addr.get("addressLocality"),
        "region": addr.get("addressRegion"),
        "published": j.get("datePosted"),
        "valid_through": j.get("validThrough"),
        "employment_type": j.get("employmentType"),
        "description": to_text(j.get("description")),
    }, ensure_ascii=False, indent=1))


def cmd_check(a):
    """Answer step 1b."""
    status, body = get(AD.format(token=a.token))
    j = job_posting(body) if status == 200 else None
    if status == 404:
        verdict, why = "closed", "HTTP 404 — the board stopped serving it"
    elif j:
        verdict, why = "open", "HTTP 200 with a JobPosting"
    elif status == 200:
        verdict, why = ("unverified",
                        "HTTP 200 but no JobPosting — a page-shape change, "
                        "not evidence the ad closed")
    else:
        verdict, why = "unverified", f"HTTP {status}"
    print(json.dumps({
        "token": a.token, "verdict": verdict, "why": why,
        "title": (j or {}).get("title"),
        "published": (j or {}).get("datePosted"),
        # Present since the 2026-12 rebuild; apply shared/ats-open-check.md.
        "valid_through": (j or {}).get("validThrough"),
        "url": AD.format(token=a.token)}, ensure_ascii=False))
    sys.exit(0 if verdict == "open" else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    li = sub.add_parser("list", help="the whole board, ten ads a page")
    li.add_argument("--search", help="matched on title and sector, locally")
    li.add_argument("--place", help="substring of the region on the card")
    li.add_argument("--type", help="e.g. Fest, Temporär, Try&Hire")
    li.add_argument("--with-detail", action="store_true",
                    help="fetch each kept ad for its town, validThrough and "
                         "full text — one request per ad")
    li.add_argument("--max-pages", type=int, default=MAX_PAGES,
                    help="stop after this many listing pages (default %(default)s)")
    li.set_defaults(fn=cmd_list)

    ad = sub.add_parser("ad", help="read one ad in full")
    ad.add_argument("--token", required=True, help="e.g. 00G6LE")
    ad.set_defaults(fn=cmd_ad)

    ck = sub.add_parser("check", help="is this ad still open? (step 1b)")
    ck.add_argument("--token", required=True)
    ck.set_defaults(fn=cmd_check)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
