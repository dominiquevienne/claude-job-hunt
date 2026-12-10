#!/usr/bin/env python3
"""Jobnow.ng (`jobnow.ng`, Nigeria), a WordPress job blog: its declared `/feed/`, then the list `/`
and the `/page/N/` it writes. **One single-employer post = one row; round-ups that mix employers are
an index, counted apart and never emitted.**

  jobnow_ng.py list [--max-pages N | --full] [--max-age DAYS] [--limit N]

THE RULES (#2020): `robots.txt` names ClaudeBot and refuses it; Claude-User falls under `*`, which
allows `/`, `/feed/` and the posts. Every URL is guarded with `agents=("claude-user",)`. 2 s between
requests.

THE ROUTE: the feed holds 10 items, with their text. The list shows about 60 posts a page (1 to 210 on
2026-12-09), newest first: id, title, date and tags, but no deadline. **So each single post is opened
once** for its «Application Closing Date», unless the feed already gave its text. That is about 60
requests a page: the default reads a declared sample of 1 list page, and `--full` walks the pages the
list writes until one is wholly older than `--max-age`.

A ROUND-UP is told by its title: «470+ Active Customer Service … Vacancies – December Week 1» — a
count or a «Week N», and «vacancies» or «jobs», and no «… at ‹employer›». It is never opened.

THE EMPLOYER: the title says «‹role› at ‹employer›», and the title can be wrong. Post 227309 is titled
«… at Linkway Electronics Limited» while its tags and its text are CashXpress Nigeria Limited's. So the
title's employer is kept only when a tag or the post's own text names it. When neither does,
`employer` is null, `employer_in_title` and `tags` carry both versions, `employer_conflict` is true,
and the run names the post: a disagreement is printed, never resolved silently.

WHAT IS EMITTED: a post whose closing date has not passed. With no closing date («Not Specified»),
only when at most `--max-age` days old (60 by default, strict). «(35 Openings)» is a field, never a
multiplier. The post's text, its author and its e-mail addresses are never emitted.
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

HOST = "jobnow.ng"
BASE = f"https://{HOST}"
FEED, LIST = BASE + "/feed/", BASE + "/"
SAMPLE_PAGES, MAX_AGE = 1, 60
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
ARTICLE = re.compile(r'<article id="post-(\d+)" class="([^"]*)">(.*?)</article>', re.S)
COMMON = {"limited", "ltd", "plc", "nigeria", "nig", "the", "company", "group", "and", "of", "for", "services", "solutions",
          "international", "global", "consulting", "ng", "inc", "llc", "co"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "employer_in_title", "employer_conflict", "tags",
        "job_title_in_post", "location", "openings", "posted", "closes", "closes_as_written")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobnow-ng] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def a_date(s):
    """«December 9, 2026» or «31st December, 2026»."""
    s = (s or "").strip().lower()
    m = re.match(r"([a-z]{3})[a-z]*\s+(\d{1,2}),?\s+(\d{4})", s)
    g = (m.group(3), m.group(1), m.group(2)) if m else None
    if not g:
        m = re.match(r"(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]{3})[a-z]*,?\s+(\d{4})", s)
        g = (m.group(3), m.group(2), m.group(1)) if m else None
    if not g or g[1] not in MONTHS:
        return None
    try:
        return datetime.date(int(g[0]), MONTHS[g[1]], int(g[2]))
    except ValueError:
        return None


def is_roundup(title):
    """A post that mixes employers: a count or a «Week N», «vacancies»/«jobs», and no «at ‹employer›»."""
    return (" at " not in title and bool(re.search(r"(?i)\b(?:vacancies|jobs)\b", title))
            and bool(re.match(r"\s*\d[\d,]*\+?\s", title) or re.search(r"(?i)\bweek\s+\d", title)))


def list_posts(page):
    out = []
    for pid, cls, block in ARTICLE.findall(page):
        t = re.search(r'<h2 class="entry-title"><a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        d = re.search(r'class="meta-date">([^<]+)<', block)
        out.append({"id": pid, "url": t.group(1), "title": text(t.group(2)), "posted": a_date(d.group(1)) if d else None,
                    "tags": re.findall(r"(?<!\S)tag-(\S+)", cls)} if t else None)
    return out


def feed_bodies(xml):
    """{post id: its text} from the feed, which carries the whole post."""
    out = {}
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        g = re.search(r"\?p=(\d+)</guid>", it)
        b = re.search(r"<content:encoded><!\[CDATA\[(.*?)\]\]></content:encoded>", it, re.S)
        if g and b and "Closing Date" in b.group(1):
            out[g.group(1)] = b.group(1)
    return out


def body_lines(markup):
    """The post's lines, from its content block down to «How to Apply» (sidebars and related posts cut)."""
    m = re.search(r'<div class="(?:entry-content|post-content)[^"]*"[^>]*>(.*)', markup, re.S)
    s = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", m.group(1) if m else markup)
    lines = [text(x) for x in re.split(r"(?i)<br\s*/?>|</(?:p|li|div|h[1-6]|td|tr)>", s)]
    lines = [x for x in lines if x]
    end = next((i for i, x in enumerate(lines) if re.match(r"(?i)how to apply", x)), None)
    return lines[:end] if end is not None else lines[:120]


def read_post(markup):
    L = body_lines(markup)
    flat = " ".join(L)
    close = re.search(r"(?i)closing date\s*:?\s*(\d{1,2}(?:st|nd|rd|th)?\s+[a-z]+,?\s+\d{4}|[a-z]+\s+\d{1,2},?\s+\d{4}|not specified)", flat)

    def labelled(label):
        return next((m.group(1).strip() for x in L for m in [re.match(rf"(?i)(?:{label})\s*:\s*(.+)", x)] if m), None)

    return {"flat": flat, "closes_as_written": close.group(1) if close else None,
            "job_title_in_post": labelled("job title|title|position"), "location": labelled("locations?")}


def key_words(name):
    return [w for w in re.findall(r"[a-z0-9]+", (name or "").lower()) if w not in COMMON and len(w) > 1] \
        or re.findall(r"[a-z0-9]+", (name or "").lower())


def employer_of(title, tags, flat):
    """(employer, the title's, conflict): the title's employer only when a tag or the post names it."""
    t = re.sub(r"\s*\(\s*\d+\s+(?:openings?|positions?|slots?)\s*\)\s*$", "", title, flags=re.I)
    named = t.rsplit(" at ", 1)[1].strip() if " at " in t else None
    if not named:
        return None, None, False
    words, role = key_words(named), set(re.findall(r"[a-z0-9]+", t.rsplit(" at ", 1)[0].lower()))
    # any significant word of the employer in a tag, bar one the role holds too (a tag also names the role);
    # in the running text, where generic words abound, only the employer's first one
    if any(w in tag.split("-") for tag in tags for w in words if w not in role) \
            or words[0] in re.findall(r"[a-z0-9]+", flat.lower()):
        return named, named, False
    return None, named, True


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    code, xml = get(FEED)
    bodies = feed_bodies(xml) if code == 200 else {}
    unread = [] if bodies else [FEED]
    if not bodies:
        note(f"{FEED}: HTTP {code}, no item with its text — not read, named here")
    seen, emitted, roundups, closed, old, unnamed, missed, opened = set(), 0, 0, 0, 0, 0, 0, 0
    conflicts, n, last, pages = [], 1, 1, 0
    while n <= last or (a.full and n == 1):
        url = LIST if n == 1 else f"{BASE}/page/{n}/"
        code, page = get(url)
        posts = list_posts(page) if code == 200 else []
        if not posts:
            if n == 1:
                die(f"{url}: HTTP {code}, no post — the markup changed; a misreading, not an empty blog.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no post — not read, named here")
            break
        pages += 1
        dates = []
        for p in posts:
            if p is None:
                missed += 1
                continue
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            if is_roundup(p["title"]):
                roundups += 1
                continue
            dates.append(p["posted"])
            markup = bodies.get(p["id"])
            if markup is None:
                code, markup = get(p["url"])
                opened += 1
                if code != 200:
                    unread.append(p["url"])
                    note(f"{p['url']}: HTTP {code} — not read, named here")
                    continue
            r = read_post(markup)
            closes = a_date(r["closes_as_written"])
            if closes and closes < today:
                closed += 1
                continue
            if not closes and (p["posted"] is None or p["posted"] < cut):
                old += 1
                continue
            employer, in_title, conflict = employer_of(p["title"], p["tags"], r["flat"])
            if conflict:
                conflicts.append(p["id"])
                note(f"post {p['id']}: the title says «{in_title}», but neither its tags ({', '.join(p['tags']) or 'none'}) nor "
                     f"its text name it — `employer` left null, both versions emitted")
            unnamed += in_title is None
            if a.limit and emitted >= a.limit:
                continue
            o = re.search(r"(?i)\(\s*(\d+)\s+(?:openings?|positions?|slots?)\s*\)", p["title"])
            rec = {"source": "jobnow-ng", "country": "NG", "ledger_id": f"jobnow-ng:{p['id']}", "id": p["id"], "url": p["url"],
                   "title": p["title"], "employer": employer, "employer_in_title": in_title, "employer_conflict": conflict,
                   "tags": p["tags"], "job_title_in_post": r["job_title_in_post"], "location": r["location"],
                   "openings": int(o.group(1)) if o else None, "posted": p["posted"].isoformat() if p["posted"] else None,
                   "closes": closes.isoformat() if closes else None, "closes_as_written": r["closes_as_written"]}
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
        if dates and all(d is not None and d < cut for d in dates):
            break
        written = {int(x) for x in re.findall(r'href="https://jobnow\.ng/page/(\d+)/?"', page)}
        total = max(written | {n}) if n == 1 else max(written | {total})
        last = n + 1 if n + 1 in written and (a.full or n < (a.max_pages or SAMPLE_PAGES)) else n
        n += 1
    scope = f"{pages} list page(s) of {total}" + ("" if a.full else " — a SAMPLE (`--full` walks until a page is wholly "
                                                  "older than the cut; every post is one request)")
    note(f"feed: {len(bodies)} post text(s); {scope}; {opened} post(s) opened, {len(unread)} unread, {missed} that do not read; "
         f"{len(seen)} distinct post(s): **single posts emitted {emitted} · round-ups set aside {roundups}** · {closed} past "
         f"their closing date · {old} with no closing date and older than {a.max_age} days (`--max-age`); title/post employer "
         f"disagreements: {len(conflicts)}{' (' + ', '.join(conflicts) + ')' if conflicts else ''}; {unnamed} emitted with no "
         f"employer in the title.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Jobnow.ng: single-employer posts only, round-ups counted apart.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the feed, then the list and its written pages; each single post opened once")
    s_.add_argument("--max-pages", type=int, help=f"sample size in list pages (default {SAMPLE_PAGES}, about 60 posts each)")
    s_.add_argument("--full", action="store_true", help="walk until a list page is wholly older than --max-age")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"a post with no closing date is emitted only at most this many days old (default {MAX_AGE})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
