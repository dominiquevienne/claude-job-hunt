#!/usr/bin/env python3
"""Hipo.ro (`www.hipo.ro`, Romania): the board's one unfiltered list, `/locuri-de-munca/cautajob`, page by page
as its pager writes it. One advert is one row.

  hipo.py list [--full] [--max-pages N] [--max-age DAYS] [--limit N]

THE RULES (#1994): `robots.txt` has one group, `*`, which refuses `/public/prvfiles/`, `/objects/` and
`/angajator/`. Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: the home page links `/locuri-de-munca/cautajob` by name. That list has no filter, states its total
(«2009 Joburi») and writes a pager; the adapter follows only the link its pager marks `page-next`. 40 adverts a
page, 51 pages on 2026-12-10. The filtered lists (`cautajobfiltre`, one trade, one town) are parts of it.

THE GAP: the pages of the list overlap, for a reason not established. On 2026-12-10 eight pages began with the seven
adverts that ended the page before, and the last page was seven short: 1 946 distinct adverts for 2 009 stated, the
same in three walks over six minutes. Adverts the list skips do exist on the trade lists: three of these held 30 of
them. So `--full` then reads every trade list the home page links (`cautajob/<trade>/Toate-Orasele/`, without its
`utm_*` parameters), each to the end of its own pager. Run on 2026-12-10, that gave 2 014 adverts for 2 009
stated, in 163 requests. The run line gives the difference that remains.

THE DATE on a card is «Actualizat la» on the advert's own page: the last update, not the publication. Employers
renew their adverts, and an old id can carry today's date. The board writes no closing date, on the card or on
the advert. So the field is `updated`, and an advert not updated for more than `--max-age` days (60 by default,
strict) is counted, never emitted.

THE PLACE on a card is a list of towns, or «Hybrid» / «Remote» INSTEAD of the towns: the mode then goes to
`work_mode` and `place` is null. The towns of such an advert are on its own page, which is not opened. «Strainatate» is
«abroad»: such an advert has no `country`.

THE EMPLOYER is as the card shows it. «Confidential» gives null and `employer_confidential: true`. Hipo posts
some adverts under its own collections («Top Jobs Romania»), and the real employer is then in the title: it is
not guessed, and `employer` keeps what the card says.

WHAT IS NOT A VACANCY: Hipo lists its own survey, «Cei Mai Doriti Angajatori», as adverts, one per town. They
are counted and set aside.

WHAT IS NEVER EMITTED OR ASKED: the advert's text, the application form, the candidate pages
(`contNouCandidat`, `logincontcandidat`) and any CV page.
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
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.hipo.ro"
BASE = f"https://{HOST}"
LIST = BASE + "/locuri-de-munca/cautajob"
HOME = BASE + "/locuri-de-munca/"
MAX_AGE = 60
MODES = {"hybrid": "hybrid", "remote": "remote"}
SURVEY = "Cei Mai Doriti Angajatori"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "employer_confidential", "place", "work_mode",
        "salary_as_shown", "updated", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hipo] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent")
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ro-RO,ro;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip() or None


def after_icon(card, icon, end):
    m = re.search(rf'<i class="[^"]*\b{icon}\b[^"]*"></i>(.*?){end}', card, re.S)
    return text(m.group(1)) if m else None


def a_date(s):
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", s or "")
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except ValueError:
        return None


def read_page(page):
    """(adverts, stated total, next address). An advert that does not read is None."""
    page = re.sub(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1>", "", page or "")
    out = []
    for card in page.split('<div class="job-item')[1:]:
        if 'class="job-title"' not in card:
            continue                    # the filter block and the total are drawn as cards too
        link = re.search(r'class="job-title" href="(/locuri-de-munca/locuri_de_munca/(\d+)/[^"]*)"', card)
        title = re.search(r"<h5[^>]*>(.*?)</h5>", card, re.S)
        firm = re.search(r'<p class="company-name">(.*?)</p>', card, re.S)
        when = a_date(after_icon(card, "fa-calendar-alt", "</small>"))
        if not (link and title and text(title.group(1)) and when):
            out.append(None)
            continue
        where = [w.strip() for w in (after_icon(card, "fa-map-marker-alt", "</span>") or "").split(",") if w.strip()]
        modes = [MODES[w.lower()] for w in where if w.lower() in MODES]
        employer = text(firm.group(1)) if firm else None
        hidden = employer == "Confidential"
        out.append({"id": link.group(2), "url": urllib.parse.urljoin(BASE, htmlmod.unescape(link.group(1))), "title": text(title.group(1)),
                    "employer": None if hidden else employer, "employer_confidential": hidden,
                    "place": ", ".join(w for w in where if w.lower() not in MODES) or None, "work_mode": ", ".join(modes) or None,
                    "salary_as_shown": after_icon(card, "fa-money-bill-alt", "</div>"), "updated": when})
    total = re.search(r"<h2[^>]*>\s*(\d+) Joburi\s*</h2>", page)
    nxt = re.search(r'<a class="page page-next"[^>]*\shref="([^"]+)"', page)
    return out, int(total.group(1)) if total else None, urllib.parse.urljoin(BASE, htmlmod.unescape(nxt.group(1))) if nxt else None


def trade_lists(home):
    """The lists of one trade, all towns, that the home page links: without their `utm_*` query, each once."""
    found = re.findall(r'href="(https://www\.hipo\.ro/locuri-de-munca/cautajob/[^/"?]+/Toate-Orasele/)(?:\?[^"]*)?"', home or "")
    return list(dict.fromkeys(htmlmod.unescape(u) for u in found))


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    oldest = today - datetime.timedelta(days=a.max_age)
    walked, totals, unread, seen = [], [], [], set()
    n = dict.fromkeys(("emitted", "old", "survey", "again", "missed", "over"), 0)

    def take(j):
        if j is None:
            n["missed"] += 1
        elif j["id"] in seen:
            n["again"] += 1
        else:
            seen.add(j["id"])
            if j["employer"] == SURVEY:
                n["survey"] += 1
            elif j["updated"] < oldest:
                n["old"] += 1
            elif a.limit and n["emitted"] >= a.limit:
                n["over"] += 1
            else:
                country = None if "Strainatate" in (j["place"] or "").split(", ") else "RO"
                rec = dict(j, source="hipo", country=country, ledger_id=f"hipo:{j['id']}", updated=j["updated"].isoformat(), closes=None)
                print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
                n["emitted"] += 1

    def walk(start):
        """Read one list to the end of its pager; return why it stopped."""
        url, here = start, []
        while url:
            if a.max_pages and len(here) >= a.max_pages:
                return f"--max-pages {a.max_pages}"
            code, page = get(url)
            adverts, total, nxt = read_page(page) if code == 200 else ([], None, None)
            if not adverts:
                unread.append(url)
                note(f"{url}: HTTP {code}, no advert read — named here, and the pages after it in its list are not read")
                return "a page that does not read"
            walked.append(url)
            here.append(url)
            if start == LIST and total is not None:
                totals.append(total)
            for j in adverts:
                take(j)
            if a.limit and n["emitted"] >= a.limit:
                return "--limit"
            if nxt in here:
                unread.append(nxt)
                note(f"{nxt}: written as the next page, and already read — this list stops here")
                return "a pager that loops"
            if nxt in walked:           # two links of the home page can lead into one list
                return "a list already read"
            url = nxt
        return "the pager ends"

    why = walk(LIST)
    pages, main = len(walked), len(seen)
    if a.full and why != "--limit":
        code, home = get(HOME)
        lists = trade_lists(home) if code == 200 else []
        if not lists:
            unread.append(HOME)
            note(f"{HOME}: HTTP {code}, no trade list found — the trade lists are not read")
        for u in lists:
            if walk(u) == "--limit":
                break
        trades = f"; {len(lists)} trade list(s), {len(walked) - pages} page(s): {len(seen) - main} advert(s) the main list had skipped"
    else:
        trades = ""
    short = totals[-1] - len(seen) if totals and why == "the pager ends" else 0
    said = " then ".join(map(str, dict.fromkeys(totals))) or "no total"
    note(f"the main list: {pages} page(s) read, stop: {why}{trades}. **{n['emitted']} emitted**, the site states {said}. "
         f"{len(seen)} distinct advert(s) read" + (f", {short} fewer than stated: the pages repeat some adverts and skip others" if short > 0 else "")
         + f"; set aside: {n['old']} not updated since {oldest.isoformat()} (--max-age {a.max_age}), {n['survey']} of the site's own survey"
         + (f", {n['over']} over --limit" if n["over"] else "") + f". {n['again']} repeat(s), {n['missed']} that do not read, {len(unread)} page(s) "
         "unread. The date is the last update; no advert writes a closing date.")
    if unread or n["missed"]:
        sys.exit(EXIT_PARTIAL)
    if not n["emitted"]:
        sys.exit(EXIT_BROKEN)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("at least 1")
    return n


def main(argv=None):
    p = argparse.ArgumentParser(description="Hipo.ro (Romania): the whole unfiltered list, 40 adverts a page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="every page the pager writes, 2 s apart (51 on 2026-12-10)")
    s_.add_argument("--full", action="store_true", help="then every trade list the home page links: finds the adverts the main list skips")
    s_.add_argument("--max-pages", type=positive, help="read at most this many pages of each list")
    s_.add_argument("--max-age", type=positive, default=MAX_AGE, help="days since the last update, strict (default 60)")
    s_.add_argument("--limit", type=positive)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
