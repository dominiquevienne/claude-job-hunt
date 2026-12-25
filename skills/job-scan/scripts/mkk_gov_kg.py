#!/usr/bin/env python3
"""Kyrgyzstan's State civil-service agency (`mkk.gov.kg`): the recruitment competitions of central
bodies, regions, towns and ayil ökmötü («сынактар», «вакансии»). Issue #2521.

  mkk_gov_kg.py list [--query "юрист"] [--max-age 60] [--pages 10] [--limit N]

THE ROUTE is the site's own WordPress API:
1. `GET /wp-json/wp/v2/categories?per_page=100&page=N&_fields=id,name` until a short page: 144
   categories on 2026-12-19, in Russian and Kyrgyz, one per body or region («Ош областы боюнча
   сынактар», «Вакансии по Чуйской области»…).
2. `GET /wp-json/wp/v2/posts?after=<window>&per_page=100&page=N&_fields=id,date,link,title,categories`,
   newest first, until a short page or `--pages`. The window is asked of the server: no older post
   is sent.

**A post is a notice, not a job**: one body announcing a competition, often for several posts.
Its title is usually the body («Өзгөн шаардык мэриясы»), sometimes the notice itself. The region is
the name of its category.

**WHAT IS NOT A COMPETITION** is told by its categories: a post whose every category is the
agency's news («Күн тартибинде», «Жаңылыктар», «Новости»), training abroad («курсы в Японии»), the
legal base or «Uncategorized» is set aside and counted. A post published with an empty title
(one in 136 on 2026-12-19, `/58663-2/02/`) is counted apart, not as a misreading. On 2026-12-19, 17 of 50 recent posts were
news. A post with a category the run cannot name (not in the category list) is kept, and counted.

`robots.txt` refuses only `/wp-admin/` to `*`. The root links no legal text (`none-found`,
2026-12-19).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
from _invisible import visible
import argparse
import datetime
import json
import re

import _adverts
from _adverts import text

HOST = "mkk.gov.kg"
API = f"https://{HOST}/wp-json/wp/v2"
SOURCE = "mkk-gov-kg"
PAGES = 10
PER = 100
NOT_A_COMPETITION = re.compile(r"(?i)новост|жаңылык|күн тартиб|курс|uncategorized|правов")
LINK = re.compile(r"^https://mkk\.gov\.kg/")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="ru-KG")


def categories_url(n):
    return f"{API}/categories?per_page={PER}&page={n}&_fields=id,name"


def posts_url(after, n):
    return f"{API}/posts?after={after}T00:00:00&per_page={PER}&page={n}&_fields=id,date,link,title,categories"


def as_list(code, body):
    """The JSON list the API answered; `None` for a refusal or anything else."""
    if code != 200:
        return None
    try:
        got = json.loads(body)
    except ValueError:
        return None
    return got if isinstance(got, list) else None


def row_of(post, names):
    """One notice, or `None` when it carries no title or no address on this host."""
    title = text((post.get("title") or {}).get("rendered") or "")
    link = post.get("link") or ""
    if not title or not LINK.match(link) or not isinstance(post.get("id"), int):
        return None
    cats = [names[c] for c in post.get("categories") or [] if c in names]
    return {"source": SOURCE, "country": "KG", "ledger_id": f"{SOURCE}:{post['id']}", "id": str(post["id"]),
            "url": link, "title": title, "employer": None,
            "region": next((c for c in cats if not NOT_A_COMPETITION.search(c)), None),
            "posted": (post.get("date") or "")[:10] or None, "closes": None, "tags": cats or None}


def is_news(post, names):
    """Every category of the post is named, and every name is one of the agency's non-competitions."""
    cats = post.get("categories") or []
    return bool(cats) and all(c in names and NOT_A_COMPETITION.search(names[c]) for c in cats)


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    names = {}
    for p in range(1, a.pages + 1):
        got = as_list(*get(categories_url(p)))
        if got is None:
            if p == 1:
                READER.die(f"{categories_url(1)}: no category list read -- a misreading, not an empty board.")
            break
        names.update({c["id"]: visible(text(c.get("name") or ""), joiners=True).strip()   # #2824: Cyrillic, the joiners mean nothing
                      for c in got if isinstance(c, dict) and "id" in c})
        if len(got) < PER:
            break
    after = (today - datetime.timedelta(days=a.max_age)).isoformat()
    seen = set()
    n = dict.fromkeys(("pages", "posts", "news", "untitled", "unnamed", "broken", "repeated", "asked", "emitted"), 0)
    stop = "the page cap"
    for p in range(1, a.pages + 1):
        url = posts_url(after, p)
        got = as_list(*get(url))
        if got is None:
            if p == 1:
                READER.die(f"{url}: no post list read -- a misreading, not an empty board.")
            n["broken"] += 1
            stop = f"page {p}, which did not read"
            break
        n["pages"] += 1
        for post in got:
            n["posts"] += 1
            if not isinstance(post, dict):
                n["broken"] += 1
                continue
            if is_news(post, names):
                n["news"] += 1
                continue
            r = row_of(post, names)
            if r is None and LINK.match(post.get("link") or "") and not text((post.get("title") or {}).get("rendered") or ""):
                n["untitled"] += 1
                continue
            if r is None:
                n["broken"] += 1
                READER.note(f"post {post.get('id')!r}: does not read as a notice")
                continue
            n["unnamed"] += any(c not in names for c in post.get("categories") or [])
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if not _adverts.wanted(f"{r['title']} {r['region'] or ''}", a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
        if len(got) < PER:
            stop = f"page {p}, the last one posted since {after}"
            break
    READER.note(f"{len(names)} categories named; {n['pages']} page(s) of posts since {after} read, {n['posts']} post(s); "
                f"stopped at {stop}; set aside: {n['news']} of the agency's news or courses, "
                f"{n['untitled']} published with an empty title"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['unnamed']} kept with a category the list does not name; {n['broken']} post(s) or page(s) "
                  f"that do not read; **{n['emitted']} notice(s) emitted** -- a notice may announce several posts.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL if n["emitted"] else _adverts.EXIT_BROKEN)


def main(argv=None):
    p = argparse.ArgumentParser(description="Kyrgyzstan's civil-service agency (mkk.gov.kg): competition notices "
                                            "from the site's WordPress API, newest first.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the notices posted in the window")
    s.add_argument("--query", action="append", default=[],
                   help="emit only notices whose title or region carries these words; may be repeated")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE,
                   help="ask only for posts of the last N days (60)")
    s.add_argument("--pages", type=int, default=PAGES, help=f"read at most N pages of {PER} ({PAGES})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
