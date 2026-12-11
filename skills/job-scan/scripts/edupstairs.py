#!/usr/bin/env python3
"""Edupstairs (`www.edupstairs.org`, South Africa): school posts copied from the provincial notices (#2282).

  edupstairs.py list [--max-age DAYS]

`/teaching-posts/` gives 16 cards a page and states its total («96 teaching posts found»); the run reads every page and compares.
Each card holds the school, the subjects, the phase, the number of posts, the publication day and the closing day: no advert is
opened. **The site relays notices published elsewhere**: `provenance` says so, and its number is never added to an official one.
The card can print the school's street: the province is emitted, the street is not. The site's section of public-service posts
(DPSA) is not read.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re

from _closing import a_date
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, declare, emit, flat, scrub

S = Site("edupstairs", "www.edupstairs.org", "en")
LIST = f"https://{S.host}/teaching-posts/"
CARD = re.compile(r'(?s)<article class="sa-tp-vacancy-card">(.*?)</article>')

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "posted", "closes"), "sweep": ("list",)}


def part(block, name, tag="div"):
    m = re.search(rf'(?s)<{tag} class="{name}">(.*?)</{tag}>', block)
    return flat(m.group(1)) if m else ""


def card(block):
    """The record of one card, or None when it does not read."""
    link = re.search(r'(?s)<h3><a href="(https://www\.edupstairs\.org/teaching-posts/(\d+)/)">(.*?)</a>', block)
    closes = re.search(r'(?s)<span class="sa-tp-closing-label">(.*?)</span>', block)
    closes, posted = a_date(flat(closes.group(1))) if closes else None, a_date(part(block, "sa-tp-card-published", "span"))
    if not link or not posted:
        return None
    province, _, street = part(block, "sa-tp-card-location").lstrip("⌖ ").partition(" · ")
    tags = [flat(x) for x in re.findall(r"(?s)<span>(.*?)</span>", (re.search(r'(?s)sa-tp-card-tags">(.*?)</div>', block) or ["", ""])[1])]
    posts = next((int(m.group(1)) for t in tags for m in [re.fullmatch(r"(\d+) posts?", t)] if m), None)
    subjects = part(block, "sa-tp-card-description")
    return declare({
        "source": "edupstairs", "country": "ZA", "ledger_id": f"edupstairs:{link.group(2)}", "id": link.group(2), "url": link.group(1),
        "title": scrub(subjects) or "Teaching post", "employer": scrub(link.group(3)), "location": province or None, "posts": posts,
        "tags": [t for t in tags if not re.fullmatch(r"\d+ posts?", t)], "provenance": "edupstairs.org, which relays a provincial notice",
        "posted": posted.isoformat(), "closes": closes.isoformat() if closes else None,
    }, never_emitted=["premises:street"] if street else ())


def cmd_list(a, get=None, today=None):
    get = get or S.get
    rows, again, missed, failed, total, n = {}, 0, 0, [], None, 0
    while n == 0 or (again + missed + len(rows) < total and n < 60):
        n += 1
        url = LIST if n == 1 else f"{LIST}?sa_tp_page={n}"
        code, page = get(url)
        blocks = CARD.findall(page) if code == 200 else []
        if n == 1:
            m = re.search(r"(\d[\d,]*) teaching posts? found", flat(page)) if code == 200 else None
            if not m:
                S.die(f"{LIST}: HTTP {code}, no «N teaching posts found» — the page did not read; this is not an empty board.", EXIT_PARTIAL)
            total = int(m.group(1).replace(",", ""))
            if total == 0:
                break
        if not blocks:
            failed.append(f"page {n} (HTTP {code})")
            break
        for r in map(card, blocks):
            if r is None:
                missed += 1
            elif r["id"] in rows:
                again += 1
            else:
                rows[r["id"]] = r
    keep, emitted = Open(today or today_utc(), max_age=a.max_age), 0
    for r in rows.values():
        if keep.keep(r["closes"], r["posted"]):
            emit(r)
            emitted += 1
    S.note(f"{len(rows)} advert(s) read on {n} page(s), the site states {total}: **{emitted} emitted**; {again} seen twice, {missed} card(s) did not read.")
    S.note(keep.said())
    if failed or missed or len(rows) + again != total:
        S.die(f"{len(rows)} read against {total} stated; {', '.join(failed) or 'no page failed'}.", EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Edupstairs, South Africa: the teaching posts it lists.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every card of the list, 16 a page")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
