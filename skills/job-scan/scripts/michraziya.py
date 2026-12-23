#!/usr/bin/env python3
"""Israel, «מכרזיה דרושים» (`jobs.michraziya.co.il`) — public- and social-sector vacancies aggregated daily from the
employers' own publications: the newest of each field (#2808). OFF BY DEFAULT: its terms forbid automated
collection (§ 6).

  michraziya.py list [--field it ...] [--limit N]

THE ROUTE, AND ITS PERMANENT BOUND: the 12 field pages `/field/<slug>` (the site's own links on `/browse`), page 1
only — 20 vacancies each, newest first, with the field's count in the page («משרות מחשוב ודיגיטל: 139 פתוחות
כעת»). **Every address with a query string, the pager included, is refused to our client (403, 2026-12-23) and is
never asked**; no post page is ever asked either — one request per post is the «הורדה המונית» (mass download)
§ 6 forbids by name. So a run reads about 240 of the root's ~5 100 and says it every time: it is a window on the
newest, never a list held against a count.

THE RECORD: id (the post's number), address (never opened), title, publishing body, city, unit, deadline (day),
who may apply, scope, field. The summary is not kept.

THE RULES (2026-12-23): `User-agent: *` allows `/` and refuses `/_e` and `/?` — the field pages are open.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
import _refusal
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "jobs.michraziya.co.il"
FIELDS = ("admin", "education", "welfare", "health", "operations", "finance", "engineering", "culture",
          "enforcement", "management", "it", "legal")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every card of the reading of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}

REFUSED = {"board": "michraziya", "host": "jobs.michraziya.co.il", "by": "terms", "clause": "§ 6",
           "says": "השימוש בלוח מותר לחיפוש עבודה ולצרכיו האישיים של המשתמש. אסור: לבצע איסוף אוטומטי (scraping), "
                   "העתקה שיטתית או הורדה המונית של תוכן; למכור, להפיץ או להעניק גישה לצד שלישי; לפגוע בתקינות הלוח "
                   "או לעקוף אמצעי אבטחה.",
           "means": "use of the board is allowed for job seeking and the user's personal needs. Forbidden: automated "
                    "collection (scraping), systematic copying or mass download of content; selling, distributing or "
                    "giving access to a third party; harming the board or bypassing security measures.",
           "note": "§ 7 forbids commercial use of the board's content without written permission",
           "at": "https://jobs.michraziya.co.il/terms?view=jobs", "read": "2026-12-23"}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[michraziya] {msg}", file=sys.stderr)


def field_url(slug):
    return f"https://{HOST}/field/{slug}"


def is_field(url):
    """A field page, page 1, no query string — nothing else is ever asked."""
    return any(url == field_url(s) for s in FIELDS)


def gate(url):
    """Off by default first (nothing is sent, not even for the rules), then the rules, then the address."""
    _refusal.stop(REFUSED)
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_field(url):
        die(f"{url}: not one of the field pages of {HOST} — never sent", EXIT_REFUSED)
    return a


def fetch(url):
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


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def stated(body):
    m = re.search(r'<meta name="description" content="[^"]{0,80}?:\s*([\d,]{1,7})\s+פתוחות כעת', body or "")
    return int(m.group(1).replace(",", "")) if m else None


def day_of(s):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def cards(body, slug):
    """`[(id or None, record or None)]` in page order."""
    out = []
    for blk in re.split(r'<li class="ps-card\b', body or "")[1:]:
        link = re.search(r'<h3 class="ps-card-title"><a href="/(\d{1,9})">(.*?)</a></h3>', blk, re.S)
        if not link or not text(link.group(2)):
            out.append((link.group(1) if link else None, None))
            continue
        ident = link.group(1)
        src = re.search(r'<div class="ps-card-source">(.*?)<button', blk, re.S)
        src = src.group(1) if src else ""
        employer = text((re.search(r'<span class="ps-card-pub">(.*?)</span>', src, re.S) or [0, ""])[1])
        rest = [text(x) for x in re.findall(r"<span>(.*?)</span>", src, re.S)]
        facts = {text(k): text(v) for k, v in re.findall(
            r'<span class="ps-fact-label">(.*?)</span>\s*<span class="ps-fact-value[^"]*">(.*?)</span>', blk, re.S)}
        out.append((ident, {
            "source": "michraziya", "ledger_id": f"michraziya:{ident}", "id": ident,
            "url": f"https://{HOST}/{ident}", "title": text(link.group(2)), "employer": employer,
            "place": rest[0] if rest else None, "unit": rest[1] if len(rest) > 1 else None, "country": "IL",
            "closes": day_of(facts.get("מועד אחרון להגשה")), "who_may_apply": facts.get("מי יכול להגיש"),
            "scope": facts.get("היקף משרה"), "field": facts.get("תחום") or slug,
        }))
    return out


def cmd_list(a, get=fetch):
    wanted = a.field or list(FIELDS)
    bad = [f for f in wanted if f not in FIELDS]
    if bad:
        die(f"--field: {', '.join(bad)} — one of {', '.join(FIELDS)}.", EXIT_REFUSED)
    out, seen, broken, total = [], set(), 0, 0
    for slug in wanted:
        url = field_url(slug)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        n = stated(body)
        if n is None:
            die(f"{url}: HTTP 200 and no «N פתוחות כעת» — the page changed, or a challenge was served.")
        got = cards(body, slug)
        if n and not got:
            die(f"{url}: HTTP 200, the page states {n} and no card was read — the markup changed.")
        total += n
        for ident, r in got:
            if ident is not None and ident in seen:
                continue
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on page 1 of {len(wanted)} field page(s), whose counts add up to {total}"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ". This board is read as a window on the "
         "newest only: every later page has a query string, which the site refuses to our client, and fetching "
         "post by post is the mass download its terms forbid.")
    if broken:
        note(f"{broken} card(s) did not read (no address or title).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Israel, michraziya: the newest public-sector vacancies of each field. "
                                            "Off by default (terms § 6).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="page 1 of each field page (about 20 each), the newest")
    s_.add_argument("--field", action="append", help=f"one of {', '.join(FIELDS)}; repeatable; default all")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
