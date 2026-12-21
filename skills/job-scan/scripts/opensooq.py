#!/usr/bin/env python3
"""OpenSooq, السوق المفتوح (`<cc>.opensooq.com`, twenty countries of the Middle East and North Africa): the
classifieds network's vacancy list, one country at a time, read from the JSON-LD each page embeds. Issue #2628.

  opensooq.py sites
  opensooq.py list --site <cc> [--limit N]

REFUSED IN WORDS, SO OFF BY DEFAULT (#2273, Q46): the terms (`/ar/termOfUse`, read 2026-12-21) allow access only
through the app, a web browser or similar user applications, «not through any robot, spider … scraping,
spidering» (§ 1.6), and forbid «automated techniques … to download, scan, extract or collect data» except search
engines and non-commercial archives (§ 6.1 (15)). No sum of money is named. The board runs only when the user has
written `boards.opensooq.terms_acknowledged: true`; `_refusal.stop` is asked before anything is sent.

THE RULES (`jo.opensooq.com/robots.txt`, 2026-12-21): the `*` group refuses the account, contact, CV-download and
job-seeker paths, `?city=`, `?sort=`, `?PostMv_page=` and paths eight deep; the vacancy list and its `?page=N` are
open. No AI agent is named. Each instance's own rules are asked before each request. Claude-User.

THE INSTANCES: the twenty subdomains whose sitemaps `jo.opensooq.com/robots.txt` names (2026-12-21), below.

THE ROUTE: the instance's root (it redirects to `/ar`) links the vacancy list, `/ar/وظائف/وظائف-شاغرة`; the adapter
takes that link from the page, never composes it, and refuses to go on when the page does not link it. The list
states «يوجد N إعلان وظيفة شاغرة» and links pages `?page=<n>`; the next page read is the lowest-numbered one linked
and not yet read. Each page embeds a JSON-LD `ItemList` of `JobPosting`s, 30 a page. N counts the list's SLOTS, and a
pinned ad also sits in the ordinary list on the same page (Iraq, 2026-12-21: 30 + 30 + 14 = 74 slots, «74» stated, 72
distinct ads), so the postings read are counted against N — a shortfall is exit 6 — and the distinct ads are said.

THE RECORD: id, title, employer, country, city, district, posted, valid-through, employment type, the ad's address.
The description is not carried (posters write telephone numbers into it), and no ad page is read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import TOKEN, ua_for
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

# The sitemaps `https://jo.opensooq.com/robots.txt` names, 2026-12-21: one subdomain per country.
SITES = ("jo", "sa", "kw", "eg", "iq", "om", "ly", "ye", "ps", "ae", "qa", "sy", "lb", "sd", "mr", "bh", "dz", "ma", "tn", "tr")
LIST_PATH = "/ar/وظائف/وظائف-شاغرة"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
HREF_RE = re.compile(r'href="(/ar/[^"?#]*)"')
PAGE_RE = re.compile(r'href="(?:https://[a-z]{2}\.opensooq\.com)?(/ar/[^"?#]*)\?page=(\d+)"')
LDJSON_RE = re.compile(r'(?s)<script[^>]*\btype="application/ld\+json"[^>]*>(.*?)</script>')
STATED_RE = re.compile(r"يوجد\s+([\d,]+)\s+إعلان وظيفة شاغرة")
MAX_PAGES = 400
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
REFUSED = {"board": "opensooq", "host": "jo.opensooq.com", "by": "terms",
           "clause": "§ 1.6 and § 6.1 (15)",
           "says": "ولكن ليس من خلال أي روبوت، عنكبوت، قارئ غير متصل بشبكة الإنترنت، تطبيقات البحث أو أي جهاز أو أداة أو طريقة يدوية أو آلية لاسترجاع المعلومات أو تنظيمها أو التنقيب عنها في المنصة عن طريق الـscraping، والـspidering أو غيرها",
           "means": "not through any robot, spider, offline reader, search application or any manual or automated device, tool or method to retrieve, organise or mine the platform's information by scraping, spidering or otherwise",
           "at": "https://jo.opensooq.com/ar/termOfUse", "read": "2026-12-21"}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[opensooq] {msg}", file=sys.stderr)


def host_of(site):
    return f"{site}.opensooq.com"


def gate(url):
    _refusal.stop(REFUSED)   # the FIRST line: before the rules file is asked for
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc not in {host_of(s) for s in SITES}:
        die(f"{url}: not an OpenSooq instance — never sent", EXIT_REFUSED)
    path = urllib.parse.unquote(parts.path)
    if path not in ("/", "/ar", LIST_PATH) or (parts.query and not re.fullmatch(r"page=\d+", parts.query)):
        die(f"{url}: only the root and the vacancy list are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(parts.netloc, Pace(parts.netloc, own=2.0)).wait()   # no Crawl-delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def postings(page):
    """Every `JobPosting` of the page's JSON-LD `ItemList`s."""
    out = []
    for block in LDJSON_RE.findall(page):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else data if isinstance(data, list) else []
        for node in nodes:
            if isinstance(node, dict) and node.get("@type") == "ItemList":
                for el in node.get("itemListElement") or []:
                    item = el.get("item") if isinstance(el, dict) else None
                    if isinstance(item, dict) and item.get("@type") == "JobPosting":
                        out.append(item)
    return out


def record(job, host):
    """One `JobPosting` → the record, or None when it cannot be named. The description is not carried."""
    ident = job.get("identifier")
    jid = str(ident.get("value") if isinstance(ident, dict) else ident or "")
    url, title = job.get("url") or "", (job.get("title") or job.get("name") or "").strip()
    parts = urllib.parse.urlsplit(url)
    if not jid.isdigit() or not title or parts.netloc != host or not parts.path.rstrip("/").endswith("/" + jid):
        return None
    place = job.get("jobLocation") or {}
    if isinstance(place, list):
        place = place[0] if place else {}
    addr = place.get("address") or {} if isinstance(place, dict) else {}
    org = job.get("hiringOrganization") or {}
    etype = job.get("employmentType")
    return {
        "source": "opensooq", "country": addr.get("addressCountry") or None,
        "ledger_id": f"opensooq:{jid}", "id": jid, "title": title,
        "employer": (org.get("name") or "").strip() or None if isinstance(org, dict) else None,
        "city": addr.get("addressLocality") or None, "region": addr.get("addressRegion") or None,
        "district": addr.get("streetAddress") or None,
        "posted": (job.get("datePosted") or "")[:10] or None, "closes": (job.get("validThrough") or "")[:10] or None,
        "contract": ", ".join(etype) if isinstance(etype, list) else etype or None,
        "url": url,
    }


def list_link(root):
    """The vacancy list's address as the root writes it, or None."""
    for href in HREF_RE.findall(root):
        if urllib.parse.unquote(href) == LIST_PATH:
            return href
    return None


def cmd_sites(a):
    for s in SITES:
        print(f"{s}\t{host_of(s)}")


def cmd_list(a):
    site = a.site.lower()
    if site not in SITES:
        die(f"{a.site!r}: not one of the {len(SITES)} instances `robots.txt` names (`sites` lists them)", EXIT_REFUSED)
    host = host_of(site)
    code, root = request(f"https://{host}/")
    if code != 200:
        die(f"https://{host}/: HTTP {code}")
    href = list_link(root)
    if not href:
        die(f"https://{host}/: the root links no vacancy list ({LIST_PATH}) — the page has changed", EXIT_PARTIAL)
    url, current, read, linked = f"https://{host}{href}", 1, set(), set()
    seen, emitted, bad, stated, pages, slots = set(), 0, 0, None, 0, 0
    while url and pages < MAX_PAGES:
        code, page = request(url)
        pages += 1
        read.add(current)
        if code != 200:
            die(f"{url}: HTTP {code} after {emitted} records", EXIT_PARTIAL)
        if stated is None:
            m = STATED_RE.search(page)
            if not m:
                die(f"{url}: no stated count — the page has changed", EXIT_PARTIAL)
            stated = int(m.group(1).replace(",", ""))
        jobs = postings(page)
        if not jobs and stated:
            die(f"{url}: no JobPosting in the page's JSON-LD — the page has changed", EXIT_PARTIAL)
        slots += len(jobs)
        for job in jobs:
            r = record(job, host)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
        linked |= {int(n) for p, n in PAGE_RE.findall(page) if urllib.parse.unquote(p) == LIST_PATH}
        left = sorted(linked - read)
        url, current = (f"https://{host}{href}?page={left[0]}", left[0]) if left else (None, None)
    note(f"{site}: {slots} postings over {pages} page(s), the list states {stated}; {len(seen)} distinct ads "
         f"({slots - bad - len(seen)} repeated in their page), {emitted} emitted, {bad} that do not read")
    note("the vacancy list and the pages it links, read from their JSON-LD; no ad page is read and no description is carried.")
    if bad or url or slots < stated:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="OpenSooq — one country's vacancy list, from its JSON-LD. Issue #2628.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sites", help="the instances `robots.txt` names (no request)")
    s.set_defaults(fn=cmd_sites)
    s = sub.add_parser("list", help="one instance's vacancy list (1 request for the root, 1 per page of 30)")
    s.add_argument("--site", required=True, help="a subdomain from `sites`, e.g. jo")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
