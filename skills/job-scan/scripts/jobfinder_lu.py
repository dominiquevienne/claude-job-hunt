#!/usr/bin/env python3
"""Jobfinder.lu (`www.jobfinder.lu`) — «The jobboard from Luxembourg», a Next.js list whose state is served in `__NEXT_DATA__`.

  jobfinder_lu.py list [--limit N]
  jobfinder_lu.py ad --id <24-hex>  |  --url https://www.jobfinder.lu/en/jobs/<24-hex>

THE LIST IS CUMULATIVE: `?page=N` SERVES THE FIRST N × 20

`/en/jobs` carries the react-query state of its search in `__NEXT_DATA__`:
`queries[search].state.data` = `{offers: [...20], meta: {hits, offset, limit,
facet}}`. **`?page=N` is a «load more», not a page**: measured 2026-12-07
10:56 UTC, `?page=2` served 40 offers from offset 0, `?page=17` and
`?page=18` the same 337 — every live offer, in one request. So the adapter
reads page one, takes `meta.hits`, and asks once for `?page=ceil(hits/20)`.

**THE WITNESSES ARE TWO, AND THE SECOND WAS AN OPEN QUESTION.** `meta.hits`
(337) and `meta.facet.status.online` (337) are the board's counts; the
contract facets (Permanent 296 · Fixed term 33 · Freelance 0 · Student job
0 · Other 8) **sum to 337 — they partition the list**, which #1428 had left
unestablished (working time partitions it too, 284 + 49 + 4; categories,
757, do not). The adapter prints the distinct ids beside `hits`.

THE RECORD, FROM THE LIST: the 24-hex id, the title from the one language
slot the advertiser filled (`en` 180, `fr` 77, `de` 64, `lb` 16 of 337,
emitted as `title_slot`) — **a slot, not a language**: the notary's French
title of 2026-12-07 sits under `en` — the company and its slug, `visible_online`,
`online_until`, `is_premium`. **The list carries no place and no contract.**

THE ADVERTISEMENT (`ad`) — `/en/jobs/<id>`, no `JobPosting` — has the offer
in `__NEXT_DATA__` too: the description (HTML, one language), hours per
week, fixed-term months, `apply_before`, the filter ids (named through the
`filters` query of `/en/jobs`, one request more). **The company object
carries a postal address, a telephone and an e-mail: never emitted**, and
the description's e-mail addresses and telephone numbers are replaced by
markers (#1238/#1321) — the notary of the advertisement read on 2026-12-07
wrote both into the text. A postal address written in the text stays, as
with every adapter that uses this scrub.

THE RULES (117 B): `Disallow: /backoffice/*` to everyone, `Allow: /`.
`/sitemap.xml` serves the application page: there is no sitemap.

Measured for #1428 (opened under #1379), 2026-12-07 10:56–11:00 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import math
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
from _withheld import withheld_a_contact, is_date
from _zero import empty_first_page
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.jobfinder.lu"
BASE = "https://www.jobfinder.lu"
LIST = BASE + "/en/jobs"
AD = BASE + "/en/jobs/{id}"
AD_RE = re.compile(r"^https://www\.jobfinder\.lu/(?:[a-z]{2}/)?jobs/([0-9a-f]{24})/?$")
ID_RE = re.compile(r"^[0-9a-f]{24}$")
NEXT_RE = re.compile(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', re.S)
PER_PAGE = 20
LANGS = ("en", "fr", "de", "lb", "pt")

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on 337 of
# the 337 offers of the run of 2026-12-07 10:59 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobfinder_lu] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            raw = r.read()
            enc = (r.headers.get("Content-Encoding") or "").strip().lower()
            if enc in ("gzip", "x-gzip") or raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            return r.getcode(), decode_body(raw, r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def queries(body, url):
    """The react-query cache of the page, by the first element of each query key."""
    m = NEXT_RE.search(body or "")
    if not m:
        die(f"{url}: HTTP 200 and no `__NEXT_DATA__` — the page changed shape.", EXIT_PARTIAL)
    try:
        d = json.loads(m.group(1))
        qs = d["props"]["pageProps"]["dehydratedState"]["queries"]
    except (ValueError, KeyError, TypeError):
        die(f"{url}: `__NEXT_DATA__` without `dehydratedState.queries` — the page changed shape.", EXIT_PARTIAL)
    out = {}
    for q in qs:
        key = q.get("queryKey") or [None]
        out.setdefault(key[0], q.get("state", {}).get("data"))
    return out


def text(markup):
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", markup or "")
    t = htmlmod.unescape(htmlmod.unescape(re.sub(r"<[^>]+>", " ", t))).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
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


def one_language(field):
    """(text, language) of a `{lang: text}` field — the advertiser writes one; `en` first if several."""
    if not isinstance(field, dict):
        return (field or None), None
    for lang in LANGS + tuple(sorted(field)):
        v = field.get(lang)
        if isinstance(v, str) and v.strip():
            return v.strip(), lang
    return None, None


def th(n):
    return f"{n:,}".replace(",", " ")


def record(o):
    offer, company = o.get("offer") or {}, o.get("company") or {}
    ident = offer.get("id")
    title, lang = one_language(offer.get("title"))
    return {
        "source": "jobfinder_lu", "country": "LU", "ledger_id": f"jobfinder_lu:{ident}", "id": ident,
        "url": AD.format(id=ident),
        "title": title, "title_slot": lang,
        "employer": (company.get("name") or "").strip() or None,
        "employer_slug": company.get("slug"),
        "posted": offer.get("visible_online"),
        "online_until": offer.get("online_until"),
        "premium": bool(offer.get("is_premium")),
    }


def cmd_list(a):
    code, body = get(LIST)
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    q = queries(body, LIST)
    data = q.get("search") or {}
    meta = data.get("meta") or {}
    hits = meta.get("hits")
    offers = data.get("offers") or []
    if not offers:
        die(empty_first_page("jobfinder_lu", "", "offer", where=LIST), EXIT_PARTIAL)
    if not isinstance(hits, int):
        die(f"{LIST}: `meta.hits` absent — no count to walk to.", EXIT_PARTIAL)
    pages = 1
    if hits > len(offers):
        pages = math.ceil(hits / PER_PAGE)
        url = f"{LIST}?page={pages}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        offers = (queries(body, url).get("search") or {}).get("offers") or []
    rows, seen = [], set()
    for o in offers:
        r = record(o)
        if not r["id"] or r["id"] in seen:
            continue
        seen.add(r["id"])
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(offers)} offer(s) in `?page={pages}`; **{len(rows)} distinct id(s)**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    n = len(rows)
    if n == hits:
        note(f"{th(n)} emitted, the board states {th(hits)} — equal.")
    else:
        note(f"{th(n)} emitted, the board states {th(hits)} — {th(abs(hits - n))} "
             + ("short" if hits > n else "more than it states") + ".")
    online = ((meta.get("facet") or {}).get("status") or {}).get("online")
    if isinstance(online, int) and online != hits:
        note(f"`facet.status.online` says {th(online)}, `hits` {th(hits)} — the board's two counts part.")


def filter_names(body, url):
    names = {}
    for group in queries(body, url).get("filters") or []:
        gname, _ = one_language(group.get("title"))
        for f in group.get("filters") or []:
            fname, _ = one_language(f.get("title"))
            names[f.get("id")] = (gname, fname)
    return names


def cmd_ad(a):
    if a.url:
        m = AD_RE.match(a.url.strip())
        if not m:
            die(f"{a.url}: not an advertisement address — expected {AD.format(id='<24-hex>')}")
        ident = m.group(1)
    else:
        ident = (a.id or "").strip().lower()
        if not ID_RE.match(ident):
            die(f"--id {a.id}: not a 24-hex id")
    url = AD.format(id=ident)
    code, body = get(url)
    if code == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    d = queries(body, url).get("offers")
    if not isinstance(d, dict) or not d.get("offer"):
        die(f"{url}: HTTP 200 and no `offers` query for this id — gone, or the page changed shape.", EXIT_PARTIAL)
    offer, company = d["offer"], d.get("company") or {}
    job = offer.get("job") or {}
    title, lang = one_language(job.get("title"))
    raw, dlang = one_language(job.get("description"))
    description, took = scrub(text(raw))
    criteria = {}
    if not a.no_names and job.get("filters"):
        code, lbody = get(LIST)
        names = filter_names(lbody, LIST) if code == 200 else {}
        for fid in job["filters"]:
            g, f = names.get(fid, (None, None))
            criteria.setdefault(g or "unnamed", []).append(f or fid)
    rec = {
        "source": "jobfinder_lu", "country": "LU", "ledger_id": f"jobfinder_lu:{ident}", "id": ident, "url": url,
        "title": title, "title_slot": lang,
        "employer": (company.get("name") or "").strip() or None,
        # the company's own `contact` (postal address, telephone, e-mail) is never emitted;
        # its city is a place, not a way to reach a person
        "employer_city": ((company.get("contact") or {}).get("address") or {}).get("city"),
        "posted": offer.get("visible_online"),
        "apply_before": offer.get("apply_before"),
        "hours_per_week": job.get("hours_per_week"),
        "fixed_term_months": job.get("fixed_term_months"),
        "criteria": criteria if criteria else job.get("filters") or [],
        "reference": job.get("reference") or None,
        "description_slot": dlang,
        "description": description,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Jobfinder.lu — the Next.js list read from __NEXT_DATA__; ?page=N is cumulative, so one request holds every offer.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every live offer — page one for the count, then ?page=ceil(hits/20)")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    d = sub.add_parser("ad", help="one offer, from its page's __NEXT_DATA__; contacts never emitted")
    g = d.add_mutually_exclusive_group(required=True)
    g.add_argument("--id")
    g.add_argument("--url")
    d.add_argument("--no-names", action="store_true", help="emit filter ids instead of reading their names on /en/jobs")
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
