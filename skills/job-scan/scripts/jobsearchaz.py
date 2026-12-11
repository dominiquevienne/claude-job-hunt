#!/usr/bin/env python3
"""JobSearch.az (`jobsearch.az`, Azerbaijan): the 30 newest adverts of a general board (#2287).

  jobsearchaz.py list [--max-age DAYS]

`/vacancies` writes its first 30 adverts in the page; each is opened for its posting day and its deadline, which stand in the data
the page is drawn from. **30 is the first screen, not the board**: the rest comes from an address on another host that answered
our client with an empty page on 2026-12-10, so nothing after the first screen is read. A run every day or two keeps up with the
board better than a longer one would.

**The site sometimes answers its list in place of an advert**, 2 times in 30 on each of two runs that day and not for the same adverts:
such an advert is counted as not read, is not asked again, and the run ends on 6.

A telephone, an e-mail and the text of the advert are in that data too: they are never emitted. An employer the board hides stays
hidden.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re

from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, flat, scrub

S = Site("jobsearch-az", "jobsearch.az", "az")
LIST = f"https://{S.host}/vacancies"
CARD = re.compile(r'(?s)<a href="/vacancies/([a-z0-9-]+-(\d+))" class="list__item__text')
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[\[\]{}(),]|[^"\[\]{}(),]+')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted", "closes"), "sweep": ("list",)}


def arguments(page):
    """{name: value} of the values the page writes once and names in its data, or None when that data is not there."""
    m = re.search(r"window\.__NUXT__=\(function\(([\w$,]*)\)\{", page)
    end = page.find("</script>", m.end()) if m else -1
    start = page.rfind("}(", m.end(), end) if end > 0 else -1
    if start < 0:
        return None
    values, now, depth = [], "", 0
    for t in TOKEN.findall(page[start + 2:end]):
        if t in "([{":
            depth += 1
        elif t in ")]}":
            depth -= 1
            if depth < 0:
                break
        if t == "," and depth == 0:
            values.append(now)
            now = ""
        else:
            now += t
    return dict(zip(m.group(1).split(","), values + [now]))


def value(raw, names):
    """The text, number or None written as `raw`, itself or through the name that stands for it."""
    raw = names.get(raw, raw)
    try:
        return json.loads({"void 0": "null"}.get(raw, raw))
    except ValueError:
        return None


def record(slug, ident, page):
    """One advert, or None when its data, its title or one of its two dates does not read."""
    names = arguments(page)
    at = page.find("vacancy:{id:") if names is not None else -1
    data = page[at:page.find("</script>", at)] if at >= 0 else ""
    one = r'("(?:[^"\\]|\\.)*"|[\w$.]+)'

    def field(name, text=data):
        m = re.search(rf"[{{,]{name}:{one}", text)
        return value(m.group(1), names) if m else None
    head = data[:data.find("company:{")]
    company = data[len(head):data.find("deadline_at:")]
    if str(field("id", head)) != ident:
        return None
    posted, closes, title = day(field("created_at", head)), day(field("deadline_at")), scrub(field("title", head))
    if not posted or not closes or not title:
        return None
    after = data[data.find("deadline_at:"):]
    listed = re.search(r"[{,]phones:\[([^\]]*)\]", company)
    phones = [value(x, names) for x in re.findall(one, listed.group(1))] if listed else []
    hidden, pay = field("hide_company", after), field("salary", after)
    took = contacts_in(flat(str(field("text", after) or ""))) + (["telephone"] if field("phone", after) or any(phones) else [])
    took += (["email"] if field("email", company) else []) + (["premises:street"] if field("address", company) else [])
    return declare({
        "source": "jobsearch-az", "country": "AZ", "ledger_id": f"jobsearch-az:{ident}", "id": ident, "url": f"{LIST}/{slug}", "title": title,
        "employer": None if hidden else scrub(field("title", company)), "salary": scrub(str(pay)) if pay else None,
        "posted": posted.isoformat(), "closes": closes.isoformat(),
    }, never_emitted=took)


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, page = get(LIST)
    found = dict((ident, slug) for slug, ident in CARD.findall(page)) if code == 200 else {}
    if not found:
        S.die(f"{LIST}: HTTP {code}, no advert — the page did not read; this is not an empty board.", EXIT_PARTIAL)
    keep, emitted, gone, failed = Open(today or today_utc(), max_age=a.max_age), 0, 0, []
    for ident, slug in found.items():
        code, page = get(f"{LIST}/{slug}")
        if code in (404, 410):
            gone += 1
            continue
        r = record(slug, ident, page) if code == 200 else None
        if r is None:
            failed.append(f"{ident} (HTTP {code}{', no advert in the page' if code == 200 and 'vacancy:{id:' not in page else ''})")
        elif keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{len(found)} advert(s) on the first screen, the newest of the board: **{emitted} emitted**; {gone} gone, {len(failed)} did not read. "
           "The page states no total and the rest of the board is not read.")
    S.note(keep.said())
    if failed:
        S.die(f"did not read: {', '.join(failed[:8])}", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JobSearch.az, Azerbaijan: the adverts of its first screen, each opened for its dates.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the 30 newest adverts")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
