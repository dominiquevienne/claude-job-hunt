#!/usr/bin/env python3
"""Abacus Job Portal: the openings of one employer that recruits with the portal of the Swiss ERP Abacus. Issue #2119.

  abacus.py list --portal 3505fa5b-0c08-49ef-852b-1a20eab2630e [--place Zürich] [--max-age 60] [--limit N]
  abacus.py ad https://app.jobportal.abaservices.ch/job-advertisement/<portal>/<publication>
  abacus.py check https://app.jobportal.abaservices.ch/job-advertisement/<portal>/<publication>

THE ROUTE is the one the portal's own page script calls for its visitors (`custom-elements.js`, read 2026-12-12):
`/api/publication/publications?job-portal-id=<portal>` for the list, `/api/publication/<publication>` for one advert. One
request gives every publication of an employer. **Not `/api/extern/v1/...`**: that is the REST API an Abacus customer
switches on for its own site, under terms of use of Abacus for the customer, kept on `media.abacus.ch`, a host we do not ask.

AN UNKNOWN PORTAL AND AN EMPTY ONE ANSWER THE SAME LIST, `[]`, both HTTP 200. So an empty list asks one thing more: the styles
of the portal, which the page also loads, answer 200 for a portal and 404 for an id that is none. An unknown publication answers
`{}`, HTTP 200.

THE RULES: `robots.txt` of the API host answers 401, so no rules could be read (`certain: False`); 2 s between requests is ours.
THE TERMS: the portal shows its visitors none of its own; the card says what was read and whom it binds.

WHAT NEVER LEAVES: the HR person's name (`HrResponsible*`) and the `Contact` block (a name and a telephone, in free text),
declared in `contacts_withheld`; the advert's text, of which only the length is given. `JobTitle` is the published title;
`PositionTitle` is the employer's internal one. `PositionLevelOfEmployment` gives one figure (100) where the title
says «80-100%», so it is not emitted: the title says it. `CompanyCity` is the employer's seat; the place of work is `PlaceOfWork*`.
Unsolicited applications are a standing entry, not an opening: counted and set aside. Apprenticeships are emitted, `training`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import urllib.parse

import _adverts
from _withheld import withheld_a_contact

SOURCE = "abacus"
API = "api.jobportal.abaservices.ch"
APP = "app.jobportal.abaservices.ch"
UUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
PORTAL = re.compile(UUID)
PAGE = re.compile(rf"/(?:job-advertisement|application-process)/({UUID})/({UUID})(?:/.*)?")
OVERVIEW = re.compile(rf"/(?:job-overview|job-advertisement|application-process)/([^/]+)(?:/.*)?")
SPONTANEOUS = re.compile(r"(?i)spontan|unsolicited|initiativbewerbung|blindbewerbung|candidature\s+libre")
TEXT = ("Introduction", "Tasks", "Requirements", "Benefits")
PEOPLE = ("Contact", "HrResponsibleFirstName", "HrResponsibleLastName")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def reader():
    return _adverts.Reader(SOURCE, API, own=2.0)


def said(v):
    """The text of a field, unescaped twice (the portal escapes its HTML twice), or None."""
    return _adverts.text(_adverts.text(v if isinstance(v, str) else "")) or None


def portal_of(arg):
    """The portal id from an id or from a portal page address, or a stop that says why."""
    arg = (arg or "").strip()
    if PORTAL.fullmatch(arg):
        return arg.lower()
    parts = urllib.parse.urlsplit(arg)
    m = OVERVIEW.fullmatch(parts.path) if parts.netloc.lower() == APP else None
    if m and PORTAL.fullmatch(m.group(1)):
        return m.group(1).lower()
    if m:
        reader().die(f"{arg}: «{m.group(1)}» is the portal's name, not its id. The id is in the address of an advert of the "
                     f"employer, or in its own careers page; a name is not turned into an id here.")
    reader().die(f"{arg}: give the portal id, as in https://{APP}/job-overview/<id>.")


def parse(body, kind):
    try:
        v = json.loads(body)
    except ValueError:
        return None
    return v if isinstance(v, kind) else None


def iso(v):
    d = _adverts.day(v) if isinstance(v, str) else None
    return d.isoformat() if d else None


def withheld_from(p):
    """What of a person the record leaves behind: the HR person's name and the `Contact` block are never copied into it."""
    return ["contact:contact_details"] if any(said(p.get(k)) for k in PEOPLE) else []


def row(p, portal):
    """(the row, unsolicited?) of one publication."""
    pid = str(p.get("PublicationId") or "").lower()
    url = p.get("PublicationUrlAbacusJobPortal") or ""
    if urllib.parse.urlsplit(url).netloc.lower() != APP:
        url = f"https://{APP}/job-advertisement/{portal}/{pid}"
    chars = sum(len(said(p.get(k)) or "") for k in TEXT)
    title = said(p.get("JobTitle"))
    withheld = withheld_from(p)
    o = {"source": SOURCE, "ledger_id": f"{SOURCE}:{portal}:{pid}", "id": pid, "url": url, "title": title,
         "employer": said(p.get("CompanyName")), "place": said(p.get("PlaceOfWorkCity")),
         "postal_code": said(p.get("PlaceOfWorkZip")), "region": said(p.get("PlaceOfWorkState")),
         "country": (said(p.get("PlaceOfWorkCountry")) or "").upper() or None,
         "posted": iso(p.get("PublicationStartDate")), "closes": iso(p.get("PublicationEndDate")),
         "description_chars": chars or None,
         "withheld_fields": withheld}
    o["contacts_withheld"] = withheld_a_contact(withheld)
    return o, bool(SPONTANEOUS.search(title or ""))


def cmd_list(a, get=None, today=None):
    portal, today = portal_of(a.portal), today or datetime.date.today()
    r = reader()
    get = get or r.get
    url = f"https://{API}/api/publication/publications?job-portal-id={portal}"
    code, body = get(url)
    pubs = parse(body, list) if code == 200 else None
    if pubs is None:
        r.die(f"{url}: HTTP {code}, not a list of publications -- a misreading, not an empty portal.", _adverts.EXIT_PARTIAL)
    if not pubs:
        code, _css = get(f"https://{API}/api/jobportals/styles/{portal}")
        if code == 404:
            r.die(f"portal {portal}: no such portal (its styles answer 404). This is not an employer without openings.")
        if code != 200:
            r.die(f"portal {portal}: an empty list, and its styles answer HTTP {code}: unknown portal or no openings, "
                  f"not established.", _adverts.EXIT_PARTIAL)
        r.note(f"**0 emitted**: portal {portal} exists (its styles answer 200) and publishes nothing today.")
        return
    found, broken = {}, 0
    for p in pubs:
        pid = str(p.get("PublicationId") or "") if isinstance(p, dict) else ""
        if (not PORTAL.fullmatch(pid) or str(p.get("AbacusJobPortalId") or "").lower() != portal
                or not said(p.get("JobTitle"))):
            broken += 1
            continue
        found.setdefault(pid.lower(), p)
    n = dict.fromkeys(("emitted", "closed", "spontaneous", "elsewhere", "aged", "set_aside", "undated", "training"), 0)
    employer = None
    for p in found.values():
        if a.limit and n["emitted"] >= a.limit:
            break
        o, spontaneous = row(p, portal)
        employer = employer or o["employer"]
        closes, posted = _adverts.day(o["closes"]), _adverts.day(o["posted"])
        if closes and closes < today:
            n["closed"] += 1
            continue
        if spontaneous:
            n["spontaneous"] += 1
            continue
        if a.place and _adverts.fold(a.place) not in _adverts.fold(" ".join(o[k] or "" for k in ("place", "postal_code", "region"))):
            n["elsewhere"] += 1
            continue
        age = (today - posted).days if posted else None
        if a.max_age is not None and age is not None and age > a.max_age:
            n["set_aside"] += 1
            continue
        _adverts.emit(o)
        n["emitted"] += 1
        n["undated"] += age is None
        n["aged"] += age is not None and age > _adverts.MAX_AGE
        n["training"] += _adverts.finish(dict(o))["training"]
    r.note(f"**{n['emitted']} emitted** from {len(found)} publication(s) of portal {portal} ({employer or 'employer not named'}); "
           f"the portal states no total of its own. "
           f"{n['spontaneous']} unsolicited-application entr(ies), not an opening, set aside. "
           f"{n['closed']} past their closing date, set aside. "
           + (f"{n['elsewhere']} not in {a.place}. " if a.place else "")
           + (f"{n['set_aside']} posted more than {a.max_age} days ago, set aside. " if a.max_age is not None else
              f"{n['aged']} posted more than {_adverts.MAX_AGE} days ago, still in the list (`--max-age` sets them aside). ")
           + f"{n['training']} apprenticeship(s) or training place(s) (`training`); {n['undated']} without a date; "
             f"{broken} entr(ies) not read. Contact names and telephones never leave the record."
           + (f" Stopped by --limit {a.limit}." if a.limit and n["emitted"] >= a.limit else ""))
    if broken:
        sys.exit(_adverts.EXIT_PARTIAL)


def advert(url):
    """(portal, publication) of an advert address, or a stop."""
    parts = urllib.parse.urlsplit(url)
    m = PAGE.fullmatch(parts.path) if parts.scheme == "https" and parts.netloc.lower() == APP else None
    if not m:
        reader().die(f"{url}: not an advert, expected https://{APP}/job-advertisement/<portal>/<publication>.")
    return m.group(1).lower(), m.group(2).lower()


def state(code, body, portal, today):
    """(`open`, `closed` or `unverified`, why, the publication)."""
    p = parse(body, dict) if code == 200 else None
    if p == {}:
        return "closed", "the portal answers an empty record for this publication", None
    if not p or not said(p.get("JobTitle")):
        return "unverified", f"HTTP {code}, no publication in the answer", None
    if str(p.get("AbacusJobPortalId") or "").lower() != portal:
        return "unverified", "the publication belongs to another portal than the address says", None
    closes = _adverts.day(p.get("PublicationEndDate"))
    if closes and closes < today:
        return "closed", f"its publication ended on {closes.isoformat()}", None
    return "open", "the portal serves the publication", p


def cmd_ad(a, get=None, today=None):
    portal, pid = advert(a.url)
    r = reader()
    what, why, p = state(*(get or r.get)(f"https://{API}/api/publication/{pid}"), portal, today or datetime.date.today())
    if not p:
        r.die(f"{a.url}: {what} -- {why}.", _adverts.EXIT_BROKEN if what == "closed" else _adverts.EXIT_PARTIAL)
    _adverts.emit(row(p, portal)[0])


def cmd_check(a, get=None, today=None):
    portal, pid = advert(a.url)
    what, why, _p = state(*(get or reader().get)(f"https://{API}/api/publication/{pid}"), portal, today or datetime.date.today())
    print(json.dumps({"url": a.url, "state": what, "evidence": why}, ensure_ascii=False))
    if what == "unverified":
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Abacus Job Portal: the openings of one employer.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every publication of one portal")
    s.add_argument("--portal", required=True, help="the portal id, or the address of a page of the portal that carries it")
    s.add_argument("--place", help="keep the openings whose place of work, postal code or canton contains this")
    s.add_argument("--max-age", type=int, help="set aside the openings published more than N days ago")
    s.add_argument("--limit", type=int, help="emit at most N openings (printed as a stop)")
    s.set_defaults(fn=cmd_list)
    for name, fn, what in (("ad", cmd_ad, "one advert"), ("check", cmd_check, "is an advert still open")):
        s = sub.add_parser(name, help=what)
        s.add_argument("url")
        s.set_defaults(fn=fn)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
