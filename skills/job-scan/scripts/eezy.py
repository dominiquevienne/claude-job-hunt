#!/usr/bin/env python3
"""Eezy (`tyopaikat.eezy.fi`) — the Finnish staffing group's board, a WordPress site since December 2026: the server-rendered listing walked by its own address `?page=N`, 12 cards a page, and printed against the number of results the page states; the ad read from its own JobPosting. **The «Yhteyshenkilö» block — the recruiter's name, e-mail, telephone — is never emitted; the client's name is withheld when the site hides it.** Issue #379.

  eezy.py list [--limit N] [--max-age 60]     one request per 12 ads, plus one per ad that states no closing date
  eezy.py ad --url <https://tyopaikat.eezy.fi/tyopaikat/<id>/>

THE SITE WAS REPLACED. Until the autumn of 2026 `/fi` was a Next.js page whose script carried a
GraphQL query to `api.eezy.fi`, which this adapter replayed. On 2026-12-10 `/fi` redirects to `/`,
a WordPress page with no such script: the adapter failed with «no app script named in the page».
The old ad address `/fi/tyopaikat/<Id>` now redirects to the listing, not to the ad.

THE RULES. `tyopaikat.eezy.fi/robots.txt` (200, 175 B): `User-agent: * / Disallow:` (empty) and
`Sitemap: https://tyopaikat.eezy.fi/sitemap_index.xml`. No Crawl-delay; 2 s is ours.

THE LIST. `/tyopaikat/` carries its results in the HTML — «Suodata työpaikkoja (262)», «Näytä 262
tulosta» — 12 `<article>` a page, and `/tyopaikat/?page=2`, the address the page's own script
writes in the address bar, is served by the server in the same way; the last page has no «Seuraava».
**The page's filters and its pager also call `/wp-json/v1/jobs` with a nonce taken from the page:
that call is never made.** A card: the ad's address, title, employer, field, first place «+N»,
working time, contract, closing date, and an analytics object (`item_id` `core:<Id>`, the id in its
own case — the key this adapter has always kept — and the places as slugs, cut at 100 characters by
the site: `places` may hold fewer than `places_stated`). The slugs are named by the page's own
location list. **Where the employer reads «Eezy» the site is hiding the client** (the ad's
JobPosting says `confidential`): `company` is null and `company_hidden` true.

AGE. An ad past its closing date is set aside. A card without one carries no posting date either,
so its page is read for `datePosted`, and an ad posted more than `--max-age` days ago is set aside:
the only such card of 2026-12-10 was posted on 2026-06-22.

THE SITEMAP IS NOT THE LIST. `job-sitemap.xml` held 309 addresses on 2026-12-10 against 262 stated
by the listing; it is not read.

THE AD. `/tyopaikat/<id>/` carries a JSON-LD JobPosting (title, description, `datePosted`,
`validThrough`, `hiringOrganization`, `jobLocation`, `industry`) and the facts box «Työaika»,
«Työsuhde», «Palkkahaitari». The description is scrubbed, and a line that carried an e-mail or a
telephone goes whole: it names the consultant. The application link's host is named, never followed.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "tyopaikat.eezy.fi"
LIST = f"https://{HOST}/tyopaikat/"
MAX_AGE = 60
MAX_PAGES = 400   # a stop for a pager that never ends, not a cap: 22 pages on 2026-12-10

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d+])(?:\+358[\s ]?|0)(?:\d[\s -]?){6,10}\d(?!\d)")
AD_RE = re.compile(r"^/(?:(?:fi|en|se)/)?tyopaikat/([A-Za-z0-9_\-]{4,40})/?$")
TOTAL_RE = re.compile(r"data-job-total>\s*\((\d+)\)")
CARD_RE = re.compile(r'<article class="pureblocks-job-highlights__card"(.*?)</article>', re.S)
LINK_RE = re.compile(r'__title"><a href="https://tyopaikat\.eezy\.fi/tyopaikat/([^/"]+)/"[^>]*>(.*?)</a>', re.S)
ITEM_RE = re.compile(r'data-analytics-job="([^"]*)"')
EMPLOYER_RE = re.compile(r'__employer">\s*<span>(.*?)</span>(?:\s*<span class="[^"]*__industry">(.*?)</span>)?', re.S)
FACT_RE = re.compile(r"<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>", re.S)
CLOSES_RE = re.compile(r'<time datetime="([^"]+)"')
OPTION_RE = re.compile(r'<option value="([^"]+)"[^>]*>(.*?)</option>', re.S)
LD_RE = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)
APPLY_RE = re.compile(r'__application[^"]*">\s*<a[^>]*href="([^"]+)"', re.S)
FEEDS = {"core": "Core", "talentadore_personell": "Personnel"}   # the names this adapter has always given them

_PACES = {}


# #1398 T5: what a `list` run must produce to count as working — the three keys were
# filled on every one of the 8 records this command emitted in the suite on 2026-12-04.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[eezy] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    """GET; the guard on the exact path, 2 s per host."""
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    if host not in _PACES:
        _PACES[host] = Pace(host, own=2.0)   # no Crawl-delay written; 2 s is ours
    _PACES[host].wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "fi"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def th(n):
    return f"{n:,}".replace(",", " ")


def text(markup):
    markup = re.sub(r"<!--.*?-->", "", markup or "", flags=re.S)
    markup = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", markup)
    markup = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>|</tr>", "\n", markup)
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    out = re.sub(r"[ \t ​]+", " ", htmlmod.unescape(markup))
    return re.sub(r"(?:\s*\n\s*)+", "\n", out).strip()


def scrub(s):
    if not s:
        return None
    s = MAIL_RE.sub("[e-mail withheld]", s)
    s = PHONE_RE.sub("[telephone withheld]", s)
    # a line that carried a telephone or an e-mail is the contact line — it names the consultant too, so the whole line goes
    s = "\n".join("[contact withheld]" if "withheld]" in line else line for line in s.split("\n"))
    return s.strip() or None


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def instant(stamp):
    """An ISO instant with its offset, or `None`."""
    try:
        d = datetime.datetime.fromisoformat(stamp or "")
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)


def company(name):
    """`(name, hidden)` — «Eezy» on a card and `confidential` in a JobPosting stand where the client would be."""
    name = (name or "").strip()
    hidden = name.lower() in ("eezy", "confidential")
    return (None if hidden else name or None), hidden


def facts(markup):
    return {text(k): text(v) or None for k, v in FACT_RE.findall(markup)}


def slug(ident):
    """The site's address for an id: lower case, hyphens run together and trimmed at both ends."""
    return re.sub(r"-{2,}", "-", ident.lower()).strip("-")


def cards(page):
    """The result cards of one page of the listing; a card this reader cannot name is `None`, to be counted."""
    start = page.find("data-job-results")
    names = {k: text(v) for k, v in OPTION_RE.findall(page[:start])}
    out = []
    for block in CARD_RE.findall(page[start:] if start >= 0 else ""):
        link, item = LINK_RE.search(block), ITEM_RE.search(block)
        try:
            item = json.loads(htmlmod.unescape(item.group(1))) if item else {}
        except ValueError:
            item = {}
        feed, _, ident = (item.get("item_id") or "").partition(":")
        if not link or not ident or slug(ident) != link.group(1):
            out.append(None)
            continue
        emp, f, closes = EMPLOYER_RE.search(block), facts(block), CLOSES_RE.search(block)
        name, hidden = company(text(emp.group(1)) if emp else None)
        more = re.search(r"\s\+(\d+)$", f.get("Sijainti") or "")
        place = re.sub(r"\s\+\d+$", "", f.get("Sijainti") or "") or None
        out.append({
            "source": "eezy", "country": "FI", "ledger_id": f"eezy:{ident}", "id": ident,
            "url": f"{LIST}{link.group(1)}/", "title": text(link.group(2)) or None,
            "company": name, "company_hidden": hidden, "agency": "Eezy",
            "fields": [text(emp.group(2))] if emp and emp.group(2) else None,
            "place": place,
            "places": [names[x] for x in (item.get("item_category2") or "").split(",") if x in names] or None,
            "places_stated": (1 + int(more.group(1)) if more else 1) if place else 0,
            "work_time": f.get("Työaika"), "employment_type": f.get("Työsuhde"),
            "closes": closes.group(1) if closes else None, "posted": None,
            "feed": FEEDS.get(feed, feed or None), "language": "fi",
        })
    return out


def cmd_list(a):
    now = utc_now()
    cut = now - datetime.timedelta(days=a.max_age)
    n = {"emitted": 0, "closed": 0, "old": 0, "unread": 0, "again": 0, "asked": 0, "undated": 0, "hidden": 0}
    seen, stated, pageno, more = set(), None, 0, True
    while more and pageno < MAX_PAGES and not (a.limit and n["emitted"] >= a.limit):
        pageno += 1
        url = LIST + (f"?page={pageno}" if pageno > 1 else "")
        code, page = request(url)
        if code != 200:
            die(f"{url}: HTTP {code} — {n['emitted']} emitted before it, the walk is incomplete", EXIT_PARTIAL)
        total, rows = TOTAL_RE.search(page), cards(page)
        if not total:
            die(f"{url}: 200 and this reader did not find the number of results the page used to state — not an empty market", EXIT_PARTIAL)
        stated = int(total.group(1))   # the latest page's word: the board moves during a walk
        if not rows:
            if stated and pageno == 1:
                die(f"{url}: the page states {stated} results and this reader found no card — the template changed; not an empty market", EXIT_PARTIAL)
            break
        more = 'class="next page-numbers"' in page
        for r in rows:
            if r is None:
                n["unread"] += 1
                continue
            if r["id"] in seen:
                n["again"] += 1
                continue
            seen.add(r["id"])
            if r["closes"] is None:
                n["asked"] += 1
                code, body = request(r["url"])
                ld = posting(body) if code == 200 else None
                r["posted"], r["closes"] = (ld or {}).get("datePosted"), (ld or {}).get("validThrough")
            closes, posted = instant(r["closes"]), instant(r["posted"])
            if closes and closes < now:
                n["closed"] += 1
                continue
            if not closes and posted and posted < cut:
                n["old"] += 1
                continue
            r["valid_through"] = (r.pop("closes") or "")[:10] or None
            r["posted"] = (r["posted"] or "")[:10] or None
            print(json.dumps(r, ensure_ascii=False))
            n["emitted"] += 1
            n["undated"] += not closes and not posted
            n["hidden"] += r["company_hidden"]
            if a.limit and n["emitted"] >= a.limit:
                break
    aside = n["closed"] + n["old"] + n["unread"]
    if a.limit and n["emitted"] >= a.limit:
        verdict = "stopped by --limit, not a shortfall"
    else:
        gap = stated - n["emitted"] - aside
        verdict = "every one accounted for" if gap == 0 else (f"{th(gap)} not met on any page" if gap > 0 else f"{th(-gap)} more met than stated")
    note(f"{th(n['emitted'])} emitted over {pageno} page(s); the listing states {th(stated)} — {verdict}. Set aside: {n['closed']} past their closing date, "
         f"{n['old']} without one and posted more than {a.max_age} days ago, {n['unread']} card(s) this reader could not name. {n['again']} met again on a later page; "
         f"{n['asked']} card(s) without a closing date had their page read for the posting date; {n['undated']} emitted undated.")
    note(f"the client's name withheld on {th(n['hidden'])} where the site hides it; the recruiter on the ad is never emitted; the listing's pages are read as served, its nonce-bearing call is never made.")


def posting(body):
    for m in LD_RE.findall(body or ""):
        try:
            d = json.loads(m)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


def took(raw):
    """What `scrub` removes from `raw`, named — its contact LINE collapses both kinds into one marker, so the names are read before it does."""
    s = MAIL_RE.sub("[e-mail withheld]", raw or "")
    return ({"e-mail"} if s != (raw or "") else set()) | ({"telephone"} if PHONE_RE.search(s) else set())


def recruiter(body):
    """What the ad's «Yhteyshenkilö» block fills, by name — the values are never read out."""
    i = body.find('<section class="pureblocks-job-content__contact"')
    block = body[i:body.find("</section>", i)] if i >= 0 else ""
    marks = {"recruiter:name": r'__contact-name">\s*[^<\s]', "recruiter:email": r'href="mailto:', "recruiter:telephone": r'href="tel:'}
    return {k for k, rx in marks.items() if re.search(rx, block)}


def record(ld, body, url):
    desc = text(ld.get("description") or "")
    head = body[max(body.find('<aside class="pureblocks-job-content__sidebar"'), 0):]
    f = facts(head[:head.find("</aside>")])
    feed, _, ident = str((ld.get("identifier") or {}).get("value") or "").partition(":")
    name, hidden = company(htmlmod.unescape((ld.get("hiringOrganization") or {}).get("name") or ""))
    spots = ld.get("jobLocation") or []
    spots = [(p.get("address") or {}) for p in (spots if isinstance(spots, list) else [spots]) if isinstance(p, dict)]
    apply_to = APPLY_RE.search(head)
    rec = {
        "source": "eezy", "country": "FI", "ledger_id": f"eezy:{ident}", "id": ident, "url": url,
        "title": htmlmod.unescape(ld.get("title") or "").strip() or None,
        "company": name, "company_hidden": hidden, "agency": "Eezy",
        "employment_type": f.get("Työsuhde"), "work_time": f.get("Työaika"), "salary_text": f.get("Palkkahaitari"),
        "place": next((p["addressLocality"] for p in spots if p.get("addressLocality")), None),
        "address": next((p["streetAddress"] for p in spots if p.get("streetAddress")), None),
        "places": list(dict.fromkeys(p[k] for p in spots for k in ("addressLocality", "addressRegion") if p.get(k))) or None,
        "fields": [htmlmod.unescape(ld["industry"])] if isinstance(ld.get("industry"), str) and ld["industry"] else None,
        "posted": (ld.get("datePosted") or "")[:10] or None, "valid_through": (ld.get("validThrough") or "")[:10] or None,
        "feed": FEEDS.get(feed, feed or None),
        "apply_host": urllib.parse.urlsplit(htmlmod.unescape(apply_to.group(1))).netloc or None if apply_to else None,   # never followed
        "description": scrub(desc),
        "language": "fi",
    }
    rec["withheld_fields"] = sorted(took(desc) | recruiter(body)) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    return rec


def cmd_ad(a):
    parts = urllib.parse.urlsplit(a.url)
    m = AD_RE.match(parts.path)
    if parts.netloc != HOST or not m:
        die(f"{a.url}: not a job address ({LIST}<id>/)")
    # the old `/fi/tyopaikat/<Id>` is the same id, and the new address writes it its own way (`slug`)
    url = f"{LIST}{slug(m.group(1))}/"
    code, body = request(url)
    if code == 404:
        die(f"{url}: HTTP 404 — gone", EXIT_GONE)
    if code != 200:
        die(f"{url}: HTTP {code}", EXIT_PARTIAL)
    ld = posting(body)
    if ld is None or slug(str((ld.get("identifier") or {}).get("value") or "").partition(":")[2]) != slug(m.group(1)):
        die(f"{url}: 200 and this reader did not find this ad's JobPosting — the template changed, or the ad is gone behind a 200", EXIT_PARTIAL)
    closes = instant(ld.get("validThrough"))
    if closes and closes < utc_now():
        die(f"{url}: closed on {ld['validThrough'][:10]} by its own `validThrough` — not emitted", EXIT_GONE)
    rec = record(ld, body, url)
    print(json.dumps(rec, ensure_ascii=False))
    note(f"{url}: read from the ad's JobPosting; the recruiter withheld; the text scrubbed; the application ({rec['apply_host'] or 'no link'}) never followed.")


def main():
    p = argparse.ArgumentParser(description="Eezy — the server-rendered listing walked page by page against the number it states; the recruiter never emitted. Issue #379.")
    sub = p.add_subparsers(dest="cmd", required=True)
    l_ = sub.add_parser("list", help="the site's list — one request per 12 ads")
    l_.add_argument("--limit", type=int)
    l_.add_argument("--max-age", type=int, default=MAX_AGE, dest="max_age", help=f"days since posting, for an ad without a closing date (default {MAX_AGE})")
    l_.set_defaults(fn=cmd_list)
    ad = sub.add_parser("ad")
    ad.add_argument("--url", required=True)
    ad.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
