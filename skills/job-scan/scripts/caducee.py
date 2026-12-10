#!/usr/bin/env python3
"""Caducee.net (`www.caducee.net`, France): the job sections of its medical classifieds. Issue #2183.

  caducee.py list [--section infirmier]... [--max-age 60] [--limit N]

THE ROUTE: one list per section, `/annonces-medicales/emploi-<section>/`, 30 notices a page, and the
pager it writes (`pN.html`). There is no page per notice: the row's address is the section's
anchor, as the site writes it.

**TWO KINDS OF NOTICE SHARE A SECTION.** Hospitals' notices carry «dd/mm/yyyy - title (employer
town)». Practitioners' own small ads carry no date: a replacement sought, a patient base for sale,
and people looking for work. Only the first kind is emitted; the others are counted.

The full text is in the list and names people: it is never emitted. `/annonces-medicales/contact.php`,
the form that writes to the advertiser, is never asked.

The list runs newest first, so a section stops after a page whose dated notices are all older than
`--max-age` days; no closing date is written. Many notices point to `softy.pro`, which
`softy.md` covers: never add the two counts.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import re

import _adverts
from _adverts import text

HOST = "www.caducee.net"
BASE = f"https://{HOST}"
SOURCE = "caducee-net"
# The job sections of the classifieds index on 2026-12-10. Premises, practices and equipment are others.
SECTIONS = ("administratif-et-medico-technique", "autre", "cadre-de-sante", "dentiste", "infirmier", "medecin", "osteopathe",
            "paramedical", "pharmacien", "sage-femme", "secretaire-medicale")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="fr-FR")

NOTICE = re.compile(r'<div id ?="ann(\d+)"(.*?)(?=<div id ?="ann\d+"|<div class="pagination|\Z)', re.S)
DATED = re.compile(r"(\d\d)/(\d\d)/(\d{4}) - (.+)", re.S)


def stated(page):
    m = re.search(r"(\d[\d\s]*) résultats?", text(page))
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def pages_named(page, section):
    return {int(n) for n in re.findall(rf'href="/annonces-medicales/emploi-{section}/p(\d+)\.html"', page)}


def notice(ident, block, section):
    """A row, or `None` for a small ad that carries no date."""
    h = re.search(r'<h2 class="post-title">(.*?)</h2>', block, re.S)
    m = DATED.fullmatch(text(h.group(1)) if h else "")
    if not m:
        return None
    title, employer = m.group(4), None
    t = re.fullmatch(r"(.*?)\s*\(((?:[^()]|\([^()]*\))*)\)", title)       # the last parenthesis, itself allowed to hold one
    if t:
        title, employer = t.group(1), t.group(2)
    places = [text(x) for x in re.findall(r'<li class="tg dpt">(.*?)</li>', block, re.S)]
    town = next((x for x in places if not re.search(r"\(\w+\)$", x)), None)
    words = (employer or "").split()
    for k in range(1, len(words)):                       # «Centre hospitalier Carcassonne»: the tail is the town
        if town and _adverts.fold(" ".join(words[-k:])) == _adverts.fold(town):
            employer = " ".join(words[:-k]).rstrip(" ,-") or employer
    kinds = [text(x) for x in re.findall(r'<li class="tg tc">(.*?)</li>', block, re.S)]
    return {"source": SOURCE, "country": "FR", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
            "url": f"{BASE}/annonces-medicales/emploi-{section}/#{ident}", "title": title, "employer": employer, "place": town,
            "region": next((x for x in places if x != town), None), "posted": f"{m.group(3)}-{m.group(2)}-{m.group(1)}",
            "kind": " · ".join(kinds) or None, "field": section,
            "training": any(re.search(r"(?i)stage|apprenti|alternance", k) for k in kinds) and len(kinds) == 1}


def cmd_list(a, get=None, today=None):
    get, today = get or READER.get, today or datetime.date.today()
    seen, unread, totals, pages = set(), [], [], 0
    old = undated = twice = training = emitted = 0
    for section in a.section or SECTIONS:
        todo, done = [1], set()
        while todo and not (a.limit and emitted >= a.limit):
            n = todo.pop(0)
            done.add(n)
            url = f"{BASE}/annonces-medicales/emploi-{section}/" + (f"p{n}.html" if n > 1 else "")
            code, page = get(url)
            found = NOTICE.findall(page) if code == 200 else []
            if not found:
                if code == 200 and stated(page) == 0:
                    totals.append(f"{section} 0")
                    break
                unread.append(f"{url} (HTTP {code})")
                continue
            pages += 1
            if n == 1:
                totals.append(f"{section} {stated(page)}")
            todo = sorted(set(todo) | (pages_named(page, section) - done))
            dated = stale = 0
            for ident, block in found:
                r = notice(ident, block, section)
                why = _adverts.verdict(r, today, a.max_age) if r else None
                dated, stale = dated + bool(r), stale + (why == "old")
                if ident in seen:
                    twice += 1
                    continue
                seen.add(ident)
                if r is None:
                    undated += 1
                elif why:
                    old += 1
                elif not (a.limit and emitted >= a.limit):
                    training += r["training"] or bool(_adverts.TRAINING.search(r["title"]))
                    emitted += 1
                    _adverts.emit(r)
            if dated and stale == dated:
                break
    READER.note(f"{pages} page(s) read in {len(totals)} section(s), {len(unread)} unread; the sections state: {', '.join(totals)} (all "
                f"ages); {len(seen)} distinct notices read, {twice} seen again; set aside: {old} posted more than {a.max_age} days ago, "
                f"{undated} small ads without a date (replacements, practices, people looking for work); **{emitted} emitted**, {training} "
                "of them internships or apprenticeships (`training`). A section stops at the first page whose dated notices are all too old.")
    if unread:
        READER.note("unread: " + "; ".join(unread[:5]))
        sys.exit(_adverts.EXIT_PARTIAL if emitted else _adverts.EXIT_BROKEN)
    if not seen:
        READER.die("no notice read in any section -- a misreading, not an empty board.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Caducee.net (France): the job sections of its medical classifieds.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the job sections and the pager each writes")
    s.add_argument("--section", action="append", choices=SECTIONS, help="one section; may be repeated (all by default)")
    s.add_argument("--max-age", type=int, default=_adverts.MAX_AGE, help="a notice posted more than N days ago is set aside (60)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
