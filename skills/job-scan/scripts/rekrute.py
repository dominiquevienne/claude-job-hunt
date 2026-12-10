#!/usr/bin/env python3
"""ReKrute (`www.rekrute.com`, Morocco): the sitemap its `robots.txt` declares, then each offer's `JobPosting` (#2213).

  rekrute.py list [--max-read N | --full] [--country ISO2] [--max-age DAYS]

THE RULES, read 2026-12-10: `robots.txt` names `Claude-User`, opens `/` and refuses `/fr/offres.html` and
`/offres.html`, the board's search. **The English search, `/en/offres.html`, is not on that list and is not
used either**: the same page in another language is what the rule means. So the number the search states is
not read by this script; the sitemap is the inventory.

THE TERMS (`/mentions-legales.html`): pages may be viewed «à titre personnel et privé», and nothing names
automation. The text of an offer is therefore not emitted, only its length.

ORDER: every `lastmod` of the sitemap is the day of the read, so the number at the end of the address gives
the order, highest first. The default reads the 200 newest, about 7 minutes; `--full` reads them all, over an hour.

**NOT ONLY MOROCCO**: the first offer of 2026-12-10 was in Tunis. `country` comes from the offer.
A «Confidential» employer is null, with `employer_confidential` true. Open applications («candidature spontanée») are emitted as `kind: general_application`.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import re

from _ldjson import one, postings
from _open import Open, add_max_age, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, sample_line, scrub

S = Site("rekrute", "www.rekrute.com", "fr-FR,fr;q=0.9")
SITEMAP = f"https://{S.host}/sitemap.xml"
OFFER = re.compile(r"^https://www\.rekrute\.com/offre-emploi-.*-(\d+)\.html$")
ISO = {"maroc": "MA", "tunisie": "TN", "algérie": "DZ", "sénégal": "SN", "côte d'ivoire": "CI", "cote d'ivoire": "CI",
       "cameroun": "CM", "gabon": "GA", "mali": "ML", "burkina faso": "BF", "bénin": "BJ", "togo": "TG", "niger": "NE",
       "guinée": "GN", "mauritanie": "MR", "congo": "CG", "république démocratique du congo": "CD", "madagascar": "MG",
       "tchad": "TD", "france": "FR", "belgique": "BE", "espagne": "ES", "canada": "CA", "libye": "LY", "egypte": "EG"}
READ = 200

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def record(ident, url, page):
    jp = next((p for p in postings(page) if isinstance(p, dict) and p.get("title")), None)
    if jp is None:
        return None
    addr = one(one(jp.get("jobLocation")).get("address"))
    said = (flat(addr.get("addressCountry")) or None)
    title = scrub(jp["title"])
    text = flat(jp.get("description"))
    employer = scrub(one(jp.get("hiringOrganization")).get("name"))
    hidden = bool(re.fullmatch(r"(?i)confidenti(?:al|elle?)", employer or ""))
    return declare({
        "source": "rekrute", "country": ISO.get((said or "").lower()), "country_as_written": said,
        "ledger_id": f"rekrute:{ident}", "id": ident, "url": url, "title": title,
        "kind": "general_application" if re.search(r"(?i)spontan", title or "") else "job",
        "employer": None if hidden else employer, "employer_confidential": hidden,
        "location": scrub(addr.get("addressLocality")), "industry": scrub(jp.get("industry")),
        "experience": scrub(jp.get("experienceRequirements")), "contract": scrub(jp.get("employmentType")),
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": (jp.get("validThrough") or "")[:10] or None,
        "description_chars": len(text),
    }, contacts_in(text))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    code, xml = get(SITEMAP)
    rows = {}
    for url, _ in entries(xml) if code == 200 else ():
        m = OFFER.match(url)
        if m:
            rows.setdefault(int(m.group(1)), url)
    if not rows:
        S.die(f"{SITEMAP}: HTTP {code}, no offer address — the sitemap did not read; this is not an empty board.", EXIT_PARTIAL)
    todo = sorted(rows.items(), reverse=True)
    todo = todo if a.full else todo[:a.max_read or READ]
    keep = Open(today or today_utc(), max_age=a.max_age)
    gone, unread, emitted, elsewhere, where = 0, [], 0, 0, collections.Counter()
    for n, url in todo:
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        r = record(str(n), url, page) if code == 200 else None
        if r is None:
            unread.append(url)
            S.note(f"{url}: HTTP {code} — not read, named here")
            continue
        if not keep.keep(r["closes"], r["posted"]):
            continue
        where[r["country"] or r["country_as_written"] or "no country"] += 1
        if a.country and r["country"] != a.country.upper():
            elsewhere += 1
            continue
        emit(r)
        emitted += 1
    S.note(f"{sample_line(len(todo), len(rows))}: **{emitted} emitted**"
           + (f", {elsewhere} open in another country than {a.country.upper()}" if a.country else "")
           + f", {gone} gone (404/410), {len(unread)} not read. The sitemap holds {len(rows)} offers; the total the search page "
             "states is not read, the rules close that page.")
    S.note(keep.said())
    if where:
        S.note("country of the open offers: " + ", ".join(f"{k} {n}" for k, n in where.most_common()) + ".")
    if unread:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="ReKrute, Morocco: the declared sitemap, then each offer's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest offers of the sitemap, each opened once")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-read", type=int, help=f"how many offers to open, newest first (default {READ})")
    g.add_argument("--full", action="store_true", help="open every offer of the sitemap (over an hour)")
    s.add_argument("--country", metavar="ISO2", help="emit only the offers of this country; the others are counted")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
