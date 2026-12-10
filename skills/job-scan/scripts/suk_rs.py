#!/usr/bin/env python3
"""SUK, Služba za upravljanje kadrovima (`www.suk.gov.rs`, Serbia): the State's civil-service
competitions, read from the table its own page fills, each with its posting and closing dates.

  suk_rs.py list [--internal] [--limit N] [--max-age DAYS]

THE RULES (#2190), read 2026-12-10: the host has no `robots.txt` (404) and no terms page; its footer
puts the site under Creative Commons BY-NC-ND 3.0 (RS). Facts and the link are taken, never the
advert's text. 3 s between requests is ours. Every address is guarded for `claude-user`.

THE ROUTE

`/konkursi/170` serves an empty table. Its script fills it by a POST to `/get-applications` on the
same host, with the form's filters and a page number; the answer is JSON,
`[{"recordsCount": N}, {"html": "<tr>..."}]`. The same fields are sent here, as plain form fields:
no token, no cookie and no header of the page is taken up.

**The filter «active» is not used: it drops the competitions that close today** (8 rows against 20,
2026-12-10). The list is newest first and goes back years (4 332), so the walk stops at the first
page whose every row was posted more than `--max-age` days ago (60).

**A challenge ends the run.** In a tab the page loads an anti-bot script (`/TSPD/`, 2026-12-10
19:18Z); this client was served none. If an answer is not the list, or not a competition's page, the
run says so and stops: no second try, no other name, and never a zero.

THE RECORD: institution, post, posting and closing dates from the row; kind, place, rank and number
of posts from the competition's own page, opened only for what is still open. An **internal**
competition («Интерни конкурс») is for people already employed by the State: set aside and counted,
emitted with `--internal`. Competitions of bodies outside the State administration name no post and
no place: `title` is then None, counted, and the link carries the rest. Text as served, Cyrillic.

The page's free text can name a person with a telephone: none of it is emitted.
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
from _open import Open, add_max_age, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.suk.gov.rs"
LIST = f"https://{HOST}/get-applications"
PAGE_SIZE = 10
MAX_PAGES = 60      # 600 competitions: over a year of them at the pace of 2026
WINDOW = 60         # days of postings walked when `--max-age 0` lifts the age limit

ROW = re.compile(r"<tr>(.*?)</tr>", re.S)
CELL = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
LINK = re.compile(r"href='(/konkurs/\d+/([0-9a-f]+))'")
DATE = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")
BOX = 'class="col-lg-7 article-box'
KIND = re.compile(r'<strong class="uppercase">\s*(Јавни|Интерни)\s+конкурс за попуњавање\s+(.*?)\s*радних места', re.S)
PLACE = re.compile(r"<strong>Место рада:\s*</strong>(.*?)</p>", re.S)
# the name of the sector can follow the rank, after a run of spaces: it is not part of it
RANK = re.compile(r",\s*звање\s+(\S.*?)(?:\s{2,}|\s*<br)", re.S)
POSTS = re.compile(r"Број извршилаца:\s*(\d+)")
CHALLENGE = re.compile(r"/TSPD/|g-recaptcha|captcha|Request Rejected|challenge-platform|support ID", re.I)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# a Serbian number: +381 or the trunk 0, an area or mobile code, 8 to 10 digits in any spacing
PHONE_RE = phone(r"(?:(?:\+|00)381[\s/.\-]?\(?0?\)?|0)[1-9](?:[\s/.\-]{0,2}\d){6,9}")

EXIT_PARTIAL, EXIT_REFUSED, EXIT_UNKNOWN = 6, 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "kind", "rank", "openings",
        "posted", "closes", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_PARTIAL):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[suk_rs] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url, form=None):
    gate(url)
    _PACE.wait()
    data = urllib.parse.urlencode(form).encode() if form else None
    req = urllib.request.Request(wire_url(url), data=data, headers={"User-Agent": UA, "Accept-Language": "sr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, decode_body(e.read(), e.headers)[0]
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def form(page):
    """The fields the page's own script sends, with no filter set."""
    return {"filters[organ]": "", "filters[location]": "", "filters[active]": "false", "filters[date_from]": "",
            "filters[date_to]": "", "filters[intern]": "false", "filters[public]": "false",
            "pageSize": PAGE_SIZE, "pageNumber": page}


def stop_unexpected(url, code, body, what):
    """The answer is not what was asked for: the run ends here, whatever was read before."""
    if code in (401, 403, 429) or CHALLENGE.search(body or ""):
        die(f"{url}: HTTP {code}, the site answered with a challenge or a refusal instead of {what}. The run stops: "
            "nothing is tried again and no other name is used. This is not an empty board.", EXIT_REFUSED)
    die(f"{url}: HTTP {code}, {len(body or '')} characters that are not {what} -- a misreading, not an empty board.")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def iso(s):
    m = DATE.search(s or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def scrub(s, where):
    """The text without an e-mail address or a telephone, and the names of what was struck."""
    took = []
    for rx, kind, mark in ((MAIL_RE, "e-mail", "[e-mail withheld]"), (PHONE_RE, "telephone", "[telephone withheld]")):
        s, n = rx.subn(mark, s or "")
        if n:
            took.append(f"{where}:{kind}")
    return s or None, took


def table(body):
    """(stated count, rows, broken rows) of one answer, or None when it is not the list."""
    try:
        d = json.loads(body)
        total, markup = int(d[0]["recordsCount"]), d[1]["html"]
    except (ValueError, TypeError, KeyError, IndexError):
        return None
    if not isinstance(markup, str):
        return None
    out, broken = [], 0
    for r in ROW.findall(markup):
        c, link = CELL.findall(r), LINK.search(r)
        if len(c) != 8 or not link or not text(c[2]) or not iso(c[4]):
            broken += 1
            continue
        out.append({"id": link.group(2), "url": f"https://{HOST}{link.group(1)}", "employer": text(c[2]),
                    "title": text(c[3]) or None, "posted": iso(c[4]), "closes": iso(c[5])})
    return total, out, broken


def detail(body):
    """What the competition's own page says, or None when it is not such a page."""
    box = (body or "").partition(BOX)[2]
    k = KIND.search(box)
    if not k:
        return None
    place, rank, posts = PLACE.search(box), RANK.search(box), POSTS.search(box)
    return {"kind": "internal" if k.group(1) == "Интерни" else "public", "group": text(k.group(2)),
            "place": (text(place.group(1)) or None) if place else None,
            "rank": (text(rank.group(1)) or None) if rank else None,
            "openings": int(posts.group(1)) if posts else None}


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or today_utc()
    o = Open(today, max_age=a.max_age)
    window = a.max_age or WINDOW
    seen, total, pages, ended = set(), None, 0, False
    n = dict.fromkeys(("emitted", "internal", "repeats", "broken", "untitled", "noplace", "struck"), 0)
    full = lambda: bool(a.limit) and n["emitted"] >= a.limit
    while not ended and not full() and pages < MAX_PAGES:
        code, body = get(LIST, form(pages + 1))
        got = table(body) if code == 200 else None
        if got is None:
            stop_unexpected(LIST, code, body, f"page {pages + 1} of the list")
        said, rows, broken = got
        total = said if total is None else total
        pages += 1
        n["broken"] += broken
        if not rows:
            if len(seen) + n["repeats"] + n["broken"] < said or not said:
                die(f"{LIST}: page {pages} holds no readable row and the site states {said} -- a misreading, not an empty board.")
            break
        ended = not broken and all((today - day(r["posted"])).days > window for r in rows)
        for r in rows:
            if full():
                break
            if r["id"] in seen:
                n["repeats"] += 1
                continue
            seen.add(r["id"])
            if not o.keep(r["closes"], r["posted"]):
                continue
            code, body = get(r["url"])
            d = detail(body) if code == 200 else None
            if d is None:
                stop_unexpected(r["url"], code, body, "the competition's page")
            if d["kind"] == "internal" and not a.internal:
                n["internal"] += 1
                continue
            title, took = scrub(r["title"], "title")
            employer, more = scrub(r["employer"], "employer")
            place, third = scrub(d["place"], "place")
            took = took + more + third
            # an international competition («Међународни») may be for a post abroad
            rec = {"source": "suk_rs", "country": None if "еђународн" in d["group"] else "RS", "ledger_id": f"suk_rs:{r['id']}",
                   "id": r["id"], "url": r["url"], "title": title, "employer": employer, "place": place, "kind": d["kind"],
                   "rank": d["rank"], "openings": d["openings"], "posted": r["posted"], "closes": r["closes"]}
            if took:
                rec["withheld_fields"] = took
                n["struck"] += 1
            if withheld_a_contact(took):
                rec["contacts_withheld"] = True
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            n["emitted"] += 1
            n["untitled"] += title is None
            n["noplace"] += place is None
    short = not ended and not full() and pages >= MAX_PAGES
    note(f"**{n['emitted']} emitted** from {len(seen)} distinct competition(s) read over {pages} page(s), newest first; the site states "
         f"{total} in all, most of them an archive. " + o.said() + f" {n['internal']} internal, open only to people the State already "
         f"employs{' (emitted: --internal)' if a.internal else ' (`--internal` emits them)'}; {n['repeats']} repeat(s); {n['broken']} row(s) not read. "
         f"{n['untitled']} emitted without the name of the post and {n['noplace']} without a place: the site gives none, the page has the text. "
         f"{n['struck']} with a contact struck."
         + (f" Stopped by --limit {a.limit}, the rest was not asked." if full() else "")
         + (f" Stopped after {MAX_PAGES} pages, before the postings of {window} days were all read." if short else ""))
    if n["broken"] or short:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="SUK (Serbia): the State's civil-service competitions still open, newest first.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the list back to the postings of --max-age days ago")
    s_.add_argument("--internal", action="store_true", help="also emit the competitions open only to people the State already employs")
    s_.add_argument("--limit", type=int, help="emit at most N competitions (printed as a stop)")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
