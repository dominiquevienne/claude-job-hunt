#!/usr/bin/env python3
"""Diesel forum (`diesel.elcat.kg`) — Kyrgyzstan's large forum, its «Вакансии» sub-forum (`showforum=243`), read on its own topic list: one topic, one offer posted by someone.

  diesel_elcat.py list [--limit N]

THE TOPIC LIST, WALKED TO THE LAST PAGE IT STATES

`/index.php?showforum=243` («Вакансии - Diesel Forum») lists 40 topics a page,
sorted by last post, and states «Страница 1 из 23» (2026-12-08 00:35 UTC). Its
own pager links `…&prune_day=100&sort_by=Z-A&sort_key=last_post&topicfilter=all
&page=N` — the topics with a post in the last hundred days — and the walk uses
that form, to the last page stated. A topic answered while the walk runs moves
up the list: ids are deduplicated, and a run says how many repeats it met.

THE RULES (2 060 bytes) leave `showforum` open and write **`Crawl-delay: 22`**:
honoured — a full run takes about nine minutes. The session id the forum puts in
its links (`s=<hex>`) is dropped from every address.

THE RECORD, FROM THE ROW (`<tr itemtype="http://schema.org/Article">`): the
topic id, its title as the poster wrote it, its address, the creation date
(`dateCreated`, «15-08-2025» → ISO), the replies and views as counted. **The
author is never emitted** (a member's name), and **no topic is opened** — the
posts carry the poster's phone. Requests go through `_gated` (#1607).

Measured for #1557 (opened under #1375), 2026-12-08 00:33–00:45 UTC.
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

from _open import Open, add_max_age, today_utc
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "diesel.elcat.kg"
BASE = "https://diesel.elcat.kg/index.php"
FIRST = BASE + "?showforum=243"
PAGE = BASE + "?showforum=243&prune_day=100&sort_by=Z-A&sort_key=last_post&topicfilter=all&page={n}"
TOPIC = BASE + "?showtopic={id}"
ROW_SPLIT = re.compile(r'<tr itemscope itemtype="http://schema\.org/Article"[^>]*data-tid="(\d+)">')
MAX_PAGES = 100
# Posters write their phone into the title («Требуется Сварщик 0555…», 41 of 886 titles on 2026-12-08):
# a run of digits and separators holding at least 9 digits, never from inside a word, is cut.
PHONE_RUN = re.compile(r"(?<!\w)\+?\d[\d\s\-()]{7,}\d")
CUT = "[phone removed]"
# «30000-50000 сом.» is a salary range, not a phone (2 of the 48 cuts of the first pass): two
# numbers of 4 to 6 digits, neither starting with 0, the first not above the second, are kept.
RANGE = re.compile(r"([1-9]\d{3,5})\s*-\s*([1-9]\d{3,5})")
# A messenger handle is a contact too («… @expert_den», 2026-12-08).
HANDLE = re.compile(r"(?<![\w.])@[A-Za-z][\w.]{2,}")


def _cut(m):
    run = m.group(0)
    r = RANGE.fullmatch(run.strip())
    if r and int(r.group(1)) <= int(r.group(2)):
        return run
    return CUT if len(re.sub(r"\D", "", run)) >= 9 else run


def without_phones(s):
    if not s:
        return s
    s = HANDLE.sub("[handle removed]", PHONE_RUN.sub(_cut, s))
    return re.sub(r"\s+", " ", s).strip() or None

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the topics of the
# run of 2026-12-08. No `employer`: a forum topic has a poster, never emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[diesel_elcat] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=1.0)  # the rules' Crawl-delay (22) is read and honoured by Pace


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "ru,ky;q=0.8,en;q=0.5"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def stated_pages(body):
    m = re.search(r"Страница \d+ из (\d+)", body or "")
    return int(m.group(1)) if m else None


def count(block, word):
    m = re.search(r"([\d\s ]+)\s*" + word, text(block) or "")
    return int(re.sub(r"\D", "", m.group(1))) if m and re.sub(r"\D", "", m.group(1)) else None


def forum_day(s, today=None):
    """«14-10-2026, 12:00», «Сегодня, 14:10», «Вчера, 19:12» → a date; the forum writes Bishkek time (UTC+6)."""
    m = re.search(r"\b(\d{2})-(\d{2})-(\d{4})\b", s or "")
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    today = today or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date()
    for word, back in (("Сегодня", 0), ("Вчера", 1)):
        if word in (s or ""):
            return (today - datetime.timedelta(days=back)).isoformat()
    return None


def topics(body, today=None):
    out = []
    parts = ROW_SPLIT.split(body or "")
    for tid, block in zip(parts[1::2], parts[2::2]):
        block = block.split("</tr>", 1)[0]
        title = re.search(r"class='topic_title'[^>]*>\s*<span itemprop=\"name\">(.*?)</span>", block, re.S)
        made = re.search(r'itemprop="dateCreated">([^<]*)<', block)
        last = re.search(r"<ul class='last_post.*?</ul>", block, re.S)
        views = re.search(r"<li class='views desc'>(.*?)</li>", block, re.S)
        rep = re.search(r'itemprop="interactionCount" content="UserComments:(\d+)"', block)  # «1 Ответ» sits after a date: read the meta
        out.append({
            "source": "diesel_elcat", "country": "KG", "ledger_id": f"diesel_elcat:{tid}", "id": tid,
            "url": TOPIC.format(id=tid),
            "title": without_phones(text(title.group(1))) if title else None,
            "posted": forum_day(made.group(1), today) if made else None,
            "last_post": forum_day(text(last.group(0)), today) if last else None,
            "pinned": "Закреплено" in block,
            "replies": int(rep.group(1)) if rep else None,
            "views": count(views.group(1), "Просм") if views else None,
        })
    return out


def cmd_list(a):
    rows, seen, raw, page, last = [], set(), 0, 1, None
    while page <= MAX_PAGES:
        url = FIRST if page == 1 else PAGE.format(n=page)
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        if page == 1:
            last = stated_pages(body)
        found = topics(body)
        if not found:
            if page == 1:
                die(f"{url}: HTTP 200 and no topic row — the forum changed shape.", EXIT_PARTIAL)
            break
        raw += len(found)
        for t in found:
            if t["id"] in seen:
                continue
            seen.add(t["id"])
            rows.append(t)
        if last is None or page >= last:
            break
        page += 1
    opened, pinned = Open(today_utc(), max_age=getattr(a, "max_age", 60)), [r for r in rows if r["pinned"]]
    out = [r for r in rows if not r["pinned"] and opened.keep(None, r["last_post"] or r["posted"])]
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"«Вакансии», topics with a post in the last 100 days: {page} of the {last} page(s) stated; "
         f"**{len(out)} emitted of {len(rows)} distinct topic(s)**" + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + (f"; {raw - len(rows)} repeat(s) met — topics answered during the walk move up the list" if raw != len(rows) else "") + ".")
    note(f"{len(pinned)} pinned topic(s), the section's own rules, counted and not emitted; {opened.said()} The age is counted from the topic's last post.")
    if last and page < last:
        note(f"the walk stopped at page {page}, a page without topic, short of the {last} stated.")


def main():
    p = argparse.ArgumentParser(description="Diesel forum, «Вакансии» — its topic list to the last page it states, under the rules' Crawl-delay of 22 s; no topic is opened, no author emitted.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every topic of the vacancy sub-forum active in the last 100 days")
    s.add_argument("--limit", type=int)
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
