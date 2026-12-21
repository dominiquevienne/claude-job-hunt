#!/usr/bin/env python3
"""Province Sud of New Caledonia (`www.province-sud.nc/avpweb`): the job vacancy notices («avis de vacance de
poste», AVP) of the province's administration. Issue #2640.

  province_sud_nc.py list [--query "infirmier"] [--limit N]

THE ROUTE is the request the notices page makes: `GET /avpweb/avp/Avp`, the endpoint its Angular bundle names
(`avp/Avp`, `searchAll`). It answers `{"data": [...], "success": true}` with EVERY published notice at once (34 on
2026-12-21): there is no page to turn. No token. `robots.txt` refuses the PDFs and `?_responseMode=binary`, never
this path.

THE RECORD: the post's title and reference (`idPs`), its place (`siteLabel`), the direction and service that
recruit, the civil-service body and category (A/B/C), the publication and closing days (`+1100`). A notice whose
closing day has passed is set aside; one that is not `PUBLICATION` too. `--query` is matched here, on the title,
place, direction, service and body: the endpoint has no search of its own.

NEVER: `createUser` and `updateUser`, which name the province's agents; the notice's PDF; the application
(`CandidatureWeb`, behind an account). The address is `/avpweb/app/avis-vacance-de-poste/<id>`, the bundle's
own route.

THE TERMS: `/mentions-legales/` reserves reproduction and names no automation (`personal-use`, 2026-12-21).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re

import _adverts
from _adverts import text
from _robots import allowed as robots_allowed  # noqa: F401  (the reader's guard asks it)

HOST = "www.province-sud.nc"
SOURCE = "province_sud_nc"
LIST = f"https://{HOST}/avpweb/avp/Avp"
PAGE = f"https://{HOST}/avpweb/app/avis-vacance-de-poste/"
STAMP = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T\d{2}:\d{2}:\d{2}([+-])(\d{2}):?(\d{2})$")
IDENT = re.compile(r"^[0-9a-f]{32}$")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="fr-NC")


def day(v):
    """The day the notice writes, `2027-01-15T00:00:00+1100` → `2027-01-15` (its own calendar), or `None`."""
    m = STAMP.match(v) if isinstance(v, str) else None
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def value(v):
    return (text(v) or None) if isinstance(v, str) and v != "None" else None


def notices_of(body):
    """The list of notices, or `None` when the answer is not a successful list."""
    try:
        j = json.loads(body or "")
    except ValueError:
        return None
    if not isinstance(j, dict) or j.get("success") is not True or not isinstance(j.get("data"), list):
        return None
    return j["data"]


def row_of(a):
    """One notice, or `None` when it lacks its id, title or closing day."""
    if not isinstance(a, dict) or not IDENT.match(str(a.get("id") or "")):
        return None
    title, closes = value(a.get("intitulePoste")), day(a.get("dateCloture"))
    if not title or not closes:
        return None
    posted = day(a.get("datePublication"))
    category = value(a.get("categorieLabel"))
    tags = [value(a.get("idPs")), value(a.get("directionLabel")), value(a.get("serviceLabel")),
            value(a.get("cadreLabel")), f"catégorie {category}" if category else None]
    return {"source": SOURCE, "country": "NC", "ledger_id": f"{SOURCE}:{a['id']}", "id": a["id"],
            "url": PAGE + a["id"], "title": title, "employer": "Province Sud", "place": value(a.get("siteLabel")),
            "posted": posted.isoformat() if posted else None, "closes": closes.isoformat(),
            "tags": [t for t in tags if t] or None, "_published": a.get("statut") == "PUBLICATION"}


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    today = today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=11))).date()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, body = get(LIST)
    notices = notices_of(body) if code == 200 else None
    if notices is None:
        READER.die(f"{LIST}: HTTP {code}, " + ("not the list" if code == 200 else "no list") +
                   " -- a misreading, not an empty board.")
    n = dict.fromkeys(("broken", "unpublished", "closed", "repeated", "unwanted", "emitted"), 0)
    seen = set()
    for raw in notices:
        r = row_of(raw)
        if r is None:
            n["broken"] += 1
            if n["broken"] <= 5:
                READER.note(f"a notice that does not read -- {str(raw.get('id') if isinstance(raw, dict) else raw)[:60]}")
            continue
        if r["id"] in seen:
            n["repeated"] += 1
            continue
        seen.add(r["id"])
        if not r.pop("_published"):
            n["unpublished"] += 1
            continue
        if r["closes"] < today.isoformat():
            n["closed"] += 1
            continue
        if a.query and not _adverts.wanted(" ".join(str(x) for x in (r["title"], r["place"], *(r["tags"] or ()))), a.query):
            n["unwanted"] += 1
            continue
        if a.limit and n["emitted"] >= a.limit:
            continue
        n["emitted"] += 1
        _adverts.emit(r)
    READER.note(f"{len(notices)} notice(s) in one answer; set aside: {n['closed']} closed, {n['unpublished']} not "
                f"published, {n['repeated']} met twice" + (f", {n['unwanted']} not matching --query" if a.query else "")
                + f"; {n['broken']} that do not read; **{n['emitted']} open notice(s) emitted**.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Province Sud of New Caledonia: the job vacancy notices of its "
                                            "administration, read through the list its page loads.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the open vacancy notices")
    s.add_argument("--query", action="append", default=[],
                   help="words matched here on title, place, direction, service and body (the list has no search)")
    s.add_argument("--limit", type=int, help="stop after N notices emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
