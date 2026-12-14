#!/usr/bin/env python3
"""jobs that make sense (`jobs.makesense.org`, France): social-impact and NGO jobs. Issue #2181.

  makesense_jobs.py list [--query "chargee-de-projet"] [--max-ads N | --full]

**OFF BY DEFAULT.** The site's terms forbid robots in writing (`shared/boards/makesense-jobs.md`, `REFUSED`):
the script stops before any request, and `checked_run.py` answers «off», until the user writes `boards.makesense-jobs.terms_acknowledged: true`.
The adapter was written from one reading of a few pages, under the owner's decision of 2026-12-14
(Q56).

THE ROUTE: `sitemap-jobs.xml`, then the `JobPosting` of each advert. Every advert is listed twice,
in French and in English, and only the French address is kept. The rules ask for 1 s between
requests, so the 4 871 French adverts (2026-12-14) would take about 85 minutes: a run opens the
newest `MAX_ADS` by the sitemap's `lastmod`, and its last line says how many it did not open.

**The kind of contract is not in the `JobPosting`.** `employmentType` said `FULL_TIME` for a CDI and
`OTHER` for an unsolicited application. The page shows the kind as a tag (`CDI`, `Stage`,
`Bénévolat`, …), and the row carries it as `kind`. Volunteering, civic service and skills
sponsorship are emitted too, and the run counts them apart.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import html
import re

import _adverts
import _refusal
import _sitemap
from _robots import allowed as robots_allowed  # noqa: F401  (the guard's own rules; tests cut it here)

HOST = "jobs.makesense.org"
SITEMAP = f"https://{HOST}/sitemap-jobs.xml"
ENTRY = re.compile(r"<loc>(https://jobs\.makesense\.org/fr/jobs/[^<]*-([A-Za-z0-9]{20}))</loc>\s*"
                   r"(?:<lastmod>([^<]*)</lastmod>)?")
KIND = re.compile(r'<div role="button" class="tag meta__tag[^"]*"[^>]*>(?:\s*<!---->)?\s*([^<]+?)\s*<')
MAX_ADS = 30

# Not a job: counted apart on the run's last line. `Stage` and `Alternance` are jobs that train, `training`.
UNPAID = ("bénévolat", "volontariat", "service civique", "mécénat de compétences")
TRAINS = ("stage", "alternance")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

READER = _adverts.Reader("makesense-jobs", HOST, own=1.0, lang="fr-FR")

REFUSED = {"board": "makesense-jobs", "host": "jobs.makesense.org", "by": "terms", "clause": "robot, spider",
           "says": "utiliser un robot, notamment d'exploration (spider), une application de recherche ou récupération de sites "
                   "Internet ou tout autre moyen permettant de récupérer ou d'indexer tout ou partie du contenu de la Plateforme, "
                   "sauf en cas d'autorisation expresse et préalable de JTMS",
           "means": "no robot, crawler or other means may retrieve or index any part of the platform without JTMS's prior permission",
           "at": "https://jobs.makesense.org/fr/p/conditions-generales", "read": "2026-12-13"}


def gate(url):
    """The guard, under this board's name: only the user's line turns the written «no», then the rules file."""
    _refusal.stop(REFUSED)
    return _adverts.Reader.gate(READER, url)


READER.gate = gate              # every request of the reader passes here first


def adverts(body):
    """`[(id, address)]` of the French adverts, the newest `lastmod` first, each once."""
    seen = {}
    for url, ident, mod in ENTRY.findall(_sitemap._text(body)):
        seen.setdefault(ident, (mod or "", url))
    return [(i, u) for i, (m, u) in sorted(seen.items(), key=lambda x: x[1][0], reverse=True)]


def kind_of(page):
    """The page's contract tag, e.g. «CDI», or `None`."""
    m = KIND.search(page or "")
    return html.unescape(m.group(1)).strip() if m else None


def cmd_list(a, get=None, today=None):
    _refusal.stop(REFUSED)          # before any request, the sitemap's included
    get = get or READER.get
    code, body = get(SITEMAP)
    found = adverts(body) if code == 200 else []
    if not found:
        READER.die(f"{SITEMAP}: HTTP {code}, no French advert address read ({_sitemap.count_says(body)}) "
                   "-- a misreading, not an empty board.")
    last = {}
    kinds = collections.Counter()

    def fetch(url):
        last["page"] = None
        c, page = get(url)
        last["page"] = page
        return c, page

    def row(p, ident, url):
        kind = kind_of(last.get("page"))
        out = {"source": READER.source, "ledger_id": f"{READER.source}:{ident}", "id": ident, "url": url,
               "title": _adverts.title_of(p), **_adverts.facts(p, "FR"), "kind": kind}
        low = (kind or "").lower()
        out["training"] = out["training"] or low in TRAINS
        if out["title"]:
            kinds[kind or "(no tag)"] += 1
        return out

    try:
        _adverts.walk(READER, found, row, queries=a.query, max_ads=None if a.full else a.max_ads,
                      max_age=a.max_age, limit=a.limit, get=fetch, today=today, ordered=True)
    finally:
        unpaid = sum(n for k, n in kinds.items() if k.lower() in UNPAID)
        if kinds:
            READER.note(f"kinds read: {', '.join(f'{k} {n}' for k, n in kinds.most_common())}; "
                        f"{unpaid} of them unpaid (volunteering, civic service, skills sponsorship), not jobs.")


def main(argv=None):
    p = argparse.ArgumentParser(description="jobs that make sense (France): social-impact and NGO jobs.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the sitemap, then the newest adverts one by one")
    _adverts.options(s, MAX_ADS, "the host asks for 1 s between two requests")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
