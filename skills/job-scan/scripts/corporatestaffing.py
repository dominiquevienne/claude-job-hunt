#!/usr/bin/env python3
"""Corporate Staffing (`www.corporatestaffing.co.ke`, Kenya): a recruitment agency's board — its own adverts and
its clients'. The list `/jobs/`, page after page as each page writes `rel="next"`, then each advert's own
JobPosting. Issue #2611.

  corporatestaffing.py list [--days 30] [--limit N]

THE RULES: `User-agent: *` / `Disallow:` (empty) — nothing refused; the request goes out under Claude-User.

THE TERMS: `/` links a privacy policy and no terms of use; the policy has no clause on automated access,
copying or AI (read 2026-12-20).

THE ROUTE: `/jobs/` shows about 40 `<article>` cards, each with its title, its advert's address
(`/job/<slug>/`) and `<time class="entry-date published" datetime=…>`; the page's head writes
`<link rel="next">`. The walk follows it and stops at the first page whose NEWEST card is older than
`--days` (default 30): the pager reaches page 50, years back, and an advert that old is closed. Each advert in
the window is read for its header block — «Job Title», «Date Posted», «Job Type», «Job Level», «Employer» (the
agency), «Industry», «Salary», «Location», «Deadline» (dd/mm/yyyy) — and the id in its `<body class="… postid-N">`.
Some adverts also carry a JSON-LD `JobPosting` (151 of 656 on 2026-12-20): its `hiringOrganization.sameAs`, when
it is a name and not an address, is the employer the agency recruits for. The description is never read into
the record.

An advert past its deadline is set aside and counted. An advert the list still shows but that answers 404 or
410 is counted as gone. An advert with no post id or no title makes the run partial. `--limit N` stops reading once N records are emitted.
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.corporatestaffing.co.ke"
BASE = f"https://{HOST}"
LIST = f"{BASE}/jobs/"
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
ARTICLE_RE = re.compile(r'(?s)<article\b.*?</article>')
CARD_LINK_RE = re.compile(r'<h2 class="entry-title"><a href="(https://www\.corporatestaffing\.co\.ke/job/[A-Za-z0-9-]+/)"')
CARD_DATE_RE = re.compile(r'<time class="entry-date published" datetime="(\d{4}-\d{2}-\d{2})')
NEXT_RE = re.compile(r'<link href="(https://www\.corporatestaffing\.co\.ke/jobs/page/\d+/)" rel="next"')
FIELD_RE = re.compile(r'(?s)<div class="kt-adv-heading[^"]*wp-block-kadence-advancedheading"[^>]*>(.*?)</div>')
POSTID_RE = re.compile(r'<body[^>]*class="[^"]*\bpostid-(\d+)')
LD_RE = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[corporatestaffing] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=1.5)).wait()   # nothing refused, no Crawl-delay; 1.5 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def list_page(markup):
    """A list page → ([(advert address, published day)], the next page as written or None)."""
    cards = []
    for art in ARTICLE_RE.findall(markup or ""):
        link, day = CARD_LINK_RE.search(art), CARD_DATE_RE.search(art)
        if link:
            cards.append((link.group(1), day.group(1) if day else None))
    nxt = NEXT_RE.search(markup or "")
    return cards, nxt.group(1) if nxt else None


def job_posting(markup):
    """An advert page → its JSON-LD JobPosting dict, or None."""
    for block in LD_RE.findall(markup or ""):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for x in d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(stamp):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", stamp or "")
    return m.group(1) if m else None


def text(v):
    return htmlmod.unescape(v).strip() if isinstance(v, str) and v.strip() else None


def fields(markup):
    """An advert page → its header block {label: value} («Job Title: …», «Deadline: dd/mm/yyyy»…) and its post id."""
    out = {}
    for block in FIELD_RE.findall(markup or ""):
        t = htmlmod.unescape(re.sub(r"<[^>]+>", "", block)).strip()
        k, sep, v = t.partition(":")
        if sep and k.strip() and v.strip() and k.strip() not in out:
            out[k.strip().lower()] = v.strip()
    m = POSTID_RE.search(markup or "")
    return out, m.group(1) if m else None


def dmy(v):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", v or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def record(url, markup):
    """An advert page → the record, or None when it cannot be named. Its header block, and the JobPosting when
    the page carries one (only some do) for the employer; never the description."""
    f, pid = fields(markup)
    jp = job_posting(markup) or {}
    title = f.get("job title") or text(jp.get("title"))
    if not pid or not title:
        return None
    org = jp.get("hiringOrganization") or {}
    same = text(org.get("sameAs"))
    employer = same if same and not re.match(r"(?i)https?://", same) else None
    et = jp.get("employmentType")
    return {
        "source": "corporatestaffing", "country": "KE",
        "ledger_id": f"corporatestaffing:{pid}", "id": pid, "title": title,
        "employer": employer, "agency": f.get("employer") or text(org.get("name")),
        "place": f.get("location"), "sector": f.get("industry") or text(jp.get("industry")),
        "contract": f.get("job type") or (", ".join(dict.fromkeys(et)) if isinstance(et, list) else text(et)),
        "level": f.get("job level"), "salary": f.get("salary"),
        "posted": dmy(f.get("date posted")) or day(jp.get("datePosted")),
        "closes": dmy(f.get("deadline")) or day(jp.get("validThrough")),
        "url": url,
    }


def cmd_list(a):
    today = datetime.date.today()
    since = (today - datetime.timedelta(days=a.days)).isoformat()
    url, pages, seen = LIST, 0, set()
    emitted = closed = bad = older = gone = 0
    stop = None
    while url and not (a.limit and emitted >= a.limit):
        code, page = request(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        cards, nxt = list_page(page)
        pages += 1
        if not cards:
            die(f"{url}: 200 but no advert card is written — the page changed; not an empty board", EXIT_PARTIAL)
        if all(d and d < since for _u, d in cards):
            stop = f"page {pages} is wholly older than {since}"
            older += len(cards)
            break
        for adv, d in cards:
            if adv in seen or (a.limit and emitted >= a.limit):
                continue
            seen.add(adv)
            if d and d < since:
                older += 1
                continue
            code, body = request(adv)
            if code in (404, 410):
                gone += 1
                continue
            r = record(adv, body) if code == 200 else None
            if r is None:
                bad += 1
                note(f"{adv}: HTTP {code}, no post id or no title")
                continue
            if r["closes"] and r["closes"] < today.isoformat():
                closed += 1
                continue
            print(json.dumps(r, ensure_ascii=False), flush=True)
            emitted += 1
        url = nxt
    note(f"{emitted} emitted from the adverts of the last {a.days} days on {pages} list pages; "
         f"{closed} past their closing date, {gone} gone (404/410) while still listed, {bad} that do not read, {older} cards older than {since} not read"
         + (f"; stopped: {stop}" if stop else "") + ("" if stop or not url else f"; stopped at --limit {a.limit}"))
    note("the list's own `rel=next` is followed, no address is composed; no description is read into a record.")
    if bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Corporate Staffing (Kenya) — /jobs/ page by page, then each advert's JobPosting. Issue #2611.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list pages, newest first, until one is wholly older than --days; each advert in the window")
    s.add_argument("--days", type=int, default=30, help="the window, in days of publication (default 30)")
    s.add_argument("--limit", type=int, help="stop once N records are emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
