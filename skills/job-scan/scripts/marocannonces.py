#!/usr/bin/env python3
"""MarocAnnonces (`www.marocannonces.com`, Morocco): the «Offres emploi» section of a classifieds site, from its sitemap (#2215).

  marocannonces.py list [--max-read N | --full] [--max-age DAYS]

ONE SECTION ONLY: the sitemap holds 16 178 notices of every kind; only `/categorie/309/Offres-emploi/` is read
(4 163 on 2026-12-10). The sections of job seekers and of CVs are never opened. A job seeker can still post in
this section («DEMANDE-DEMPLOI»): the address says so, the notice is counted and never opened.

THE CLOSING DATE IS NOT THE ADVERTISER'S: on the notices read, `validThrough` is 180 days after the posting.
It is emitted as `site_valid_through` and never decides. `datePosted` and `--max-age` (60 days) decide.

THE TERMS (`/conditions-utilisation.html`) forbid reproducing the site and passing on what it holds; nothing
names automation. The text is not emitted, only its length. The employer is often «Confidentiel»: `employer`
is then null and `employer_confidential` true. Telephones stand in the texts and are never emitted.

THE TWO COUNTS DIFFER: the section's own page states 11 380 offers, the sitemap holds 4 163, the oldest of
2026-10-11. Both are printed; the gap is not explained. The default reads the 200 newest (about 7 minutes).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import re
import urllib.parse

from _ldjson import one, postings
from _open import Open, add_max_age, day, today_utc
from _site import EXIT_PARTIAL, Site, contacts_in, declare, emit, entries, flat, sample_line, scrub

S = Site("marocannonces", "www.marocannonces.com", "fr-FR,fr;q=0.9")
INDEX = f"https://{S.host}/sitemap.xml"
SECTION = f"https://{S.host}/categorie/309/Emploi/Offres-emploi.html"
CHILD = re.compile(r"^https://www\.marocannonces\.com/sitemap-annonces-\d+\.xml(?:\.gz)?$")
NOTICE = re.compile(r"^https://www\.marocannonces\.com/categorie/309/Offres-emploi/annonce/(\d+)/([^/]+)\.html$")
SEEKER = re.compile(r"(?i)\bdemandes? d ?emploi\b|^(?:je |j )?(?:re)?cherche (?:un |une |du |d )?(?:emploi|travail|poste|stage)\b|^je suis\b")
READ = 200

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}


def words(slug):
    return re.sub(r"[\W_]+", " ", urllib.parse.unquote(slug)).strip()


def record(ident, url, page):
    jp = next((p for p in postings(page) if isinstance(p, dict) and p.get("title")), None)
    if jp is None:
        return None
    addr = one(one(jp.get("jobLocation")).get("address"))
    employer = scrub(one(jp.get("hiringOrganization")).get("name"))
    hidden = bool(re.fullmatch(r"(?i)confidentiel(?:le)?", employer or ""))
    title, text = scrub(jp["title"]), flat(jp.get("description"))
    salary = flat(str(one(one(jp.get("baseSalary")).get("value")).get("value") or "")) or None
    contract = scrub(jp.get("employmentType"))
    return declare({
        "source": "marocannonces", "country": "MA", "ledger_id": f"marocannonces:{ident}", "id": ident, "url": url,
        "title": title, "kind": "internship" if re.search(r"(?i)\bstages?\b|\bstagiaires?\b", title or "") else "job",
        "employer": None if hidden else employer, "employer_confidential": hidden,
        "location": scrub(addr.get("addressLocality")), "industry": scrub(jp.get("industry")),
        "contract": None if contract == "A discuter" else contract,
        "salary_mad_month": None if salary == "A discuter" else salary,
        "posted": (jp.get("datePosted") or "")[:10] or None, "closes": None,
        "site_valid_through": (jp.get("validThrough") or "")[:10] or None, "description_chars": len(text),
    }, contacts_in(text))


def cmd_list(a, get=None, today=None):
    get = get or S.get
    today = today or today_utc()
    code, xml = get(INDEX)
    kids = [u for u, _ in entries(xml) if CHILD.match(u)] if code == 200 else []
    if not kids:
        S.die(f"{INDEX}: HTTP {code}, no notice sitemap — it did not read; this is not an empty board.", EXIT_PARTIAL)
    rows, other, unread = {}, 0, []
    for k in kids:
        code, xml = get(k)
        got = entries(xml) if code == 200 else []
        if not got:
            unread.append(k)
            S.note(f"{k}: HTTP {code}, no address — not read, named here")
        for url, mod in got:
            m = NOTICE.match(url)
            if m:
                rows.setdefault(m.group(1), (mod or "", url, words(m.group(2))))
            else:
                other += 1
    if not rows:
        S.die(f"{len(kids)} sitemap(s) read, {other} address(es), none of section 309 — the section moved; not an empty board.", EXIT_PARTIAL)
    code, page = get(SECTION)
    m = re.search(r"([\d\s]+?)\s*d'Offres\s+emploi", flat(page)) if code == 200 else None
    stated = int(re.sub(r"\s", "", m.group(1))) if m and m.group(1).strip() else None
    seekers = [r for r in rows.values() if SEEKER.search(r[2])]
    todo = sorted(((i, r) for i, r in rows.items() if not SEEKER.search(r[2])), key=lambda x: (x[1][0], int(x[0])), reverse=True)
    n_jobs = len(todo)
    todo = todo if a.full else todo[:a.max_read or READ]
    keep, gone, emitted = Open(today, max_age=a.max_age), 0, 0
    for ident, (_, url, _w) in todo:
        code, page = get(url)
        if code in (404, 410):
            gone += 1
            continue
        r = record(ident, url, page) if code == 200 else None
        if r is None:
            unread.append(url)
            S.note(f"{url}: HTTP {code} — not read, named here")
            continue
        if keep.keep(None, r["posted"]):
            emit(r)
            emitted += 1
    dates = [day(r[0]) for r in rows.values() if day(r[0])]
    S.note(f"{sample_line(len(todo), n_jobs)}: **{emitted} emitted**, {gone} gone (404/410), {len(unread)} not read; "
           f"{len(seekers)} job-seeker notice(s) counted and not opened; {other} address(es) of other sections not read.")
    S.note(keep.said())
    S.note((f"the section's page states {stated} offers" if stated is not None else "the section's page gave no total — no witness this run")
           + f"; the sitemap holds {len(rows)}" + (f", of {min(dates)} to {max(dates)}" if dates else "") + ".")
    if unread:
        raise SystemExit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="MarocAnnonces, Morocco: the job-offer section of the sitemap, then each notice's JobPosting.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the newest job offers of the sitemap, each opened once")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-read", type=int, help=f"how many notices to open, newest first (default {READ})")
    g.add_argument("--full", action="store_true", help="open every notice of the section (over two hours)")
    add_max_age(s)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
