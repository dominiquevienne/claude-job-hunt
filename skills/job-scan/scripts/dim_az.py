#!/usr/bin/env python3
"""DİM, civil service competitions (`exidmet.dim.gov.az`, Azerbaijan): the vacant posts of State bodies put to
competition by the State Examination Centre (Dövlət İmtahan Mərkəzi). Issue #2659.

  dim_az.py list [--query "hüquq"] [--closed] [--campaigns 4] [--limit N]

THE ROUTE: `/dqq/Elan/MsbElanlar` lists the campaigns, newest first, two at a time (type A and type B). Each
block states the day it was announced («1 dekabr 2026-cı il tarixdə elan edilmiş») and the end of document intake
(«Sənəd qəbulu 15 dekabr 2026-cı il tarixində başa çatmışdır»), and links its posts at
`/dqq/Elan/MsbMshElanList?ElanID=N`. A campaign is OPEN while its intake end day is today or later (Baku time);
only open campaigns are read, unless `--closed` asks for the newest ones whatever their state. A block whose
intake day does not read is counted, not guessed.

A POST is a line under its State body («1. Dövlət Ehtiyatları Agentliyi (4 vəzifə üzrə 4 yer)»): the body,
department, sector and post, then «(1 yer)», and the address of its details. Interviews are open only to holders
of a valid civil service certificate (DİM's test), or to the two exceptions the page names. Never read: the
registration form, the account, the reports.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import re

import _adverts
from _adverts import text

HOST = "exidmet.dim.gov.az"
SOURCE = "dim-az"
CAMPAIGNS = f"https://{HOST}/dqq/Elan/MsbElanlar"
POSTS = f"https://{HOST}/dqq/Elan/MsbMshElanList?ElanID="
DETAILS = f"https://{HOST}/dqq/Elan/MsbMshVezElanDetails"
BAKU = datetime.timezone(datetime.timedelta(hours=4))
MONTHS = ("yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avqust", "sentyabr", "oktyabr", "noyabr",
          "dekabr")
DAY = r"(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})-c[ıiuü] il"
BLOCK = re.compile(r"(?s)<td>\s*<p>(.*?)</td>")
ANNOUNCED = re.compile(DAY + r" tarixdə elan edilmiş")
INTAKE = re.compile(r"Sənəd qəbulu " + DAY)
CAMPAIGN = re.compile(r'href="/dqq/Elan/MsbMshElanList\?ElanID=(\d{1,7})"')
KIND = re.compile(r'>([AB]) n(?:ö|&#246;)v(?:ü|&#252;)<')
BODY = re.compile(r'(?s)<div class="panel panel-default">.*?<a class="collapsed"[^>]*>\s*\d{1,4}\.\s*(.*?)</a>(.*?)'
                  r'(?=<div class="panel panel-default">|\Z)')
POST = re.compile(r'(?s)<li>\s*<span>(.*?)</span>\s*<br />\s*<a href="/dqq/Elan/MsbMshVezElanDetails\?'
                  r'ElanID=(\d{1,7})&amp;TeshKodu=(\d{1,9})&amp;VakKodu=(\d{1,9})"')
PLACES = re.compile(r"\s*\((\d{1,4}) yer\)\s*$")
COUNT = re.compile(r"\s*\(\d{1,5} vəzifə üzrə \d{1,5} yer\)\s*$")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="az-AZ")


def day(m, at=0):
    """The date of a `DAY` match whose groups start at `at`, or `None`."""
    try:
        return datetime.date(int(m.group(at + 3)), MONTHS.index(m.group(at + 2)) + 1, int(m.group(at + 1)))
    except (ValueError, IndexError):
        return None


def campaigns(page):
    """`[{id, kind, announced, closes}]`, newest first; a block that does not read is `None`."""
    out = []
    for block in BLOCK.findall(page):
        c = CAMPAIGN.search(block)
        if not c:
            continue                                    # not a campaign's block
        a, i, k = ANNOUNCED.search(block), INTAKE.search(block), KIND.search(block)
        closes = day(i) if i else None
        if closes is None:
            out.append(None)
            continue
        out.append({"id": c.group(1), "kind": k.group(1) if k else None,
                    "announced": day(a) if a else None, "closes": closes})
    return out


def posts(page, campaign):
    """`[row]` of one campaign's page; a post that does not read is `None`."""
    out = []
    for body, block in BODY.findall(page):
        employer = text(COUNT.sub("", html.unescape(text(body)))) or None
        for span, elan, tesh, vak in POST.findall(block):
            line = re.sub(r"\s+,", ",", text(html.unescape(span)))
            m = PLACES.search(line)
            title = text(PLACES.sub("", line)) if m else line
            if not title or elan != campaign["id"]:
                out.append(None)
                continue
            ident = f"{elan}-{vak}"
            out.append({"source": SOURCE, "country": "AZ", "ledger_id": f"{SOURCE}:{ident}", "id": ident,
                        "url": f"{DETAILS}?ElanID={elan}&TeshKodu={tesh}&VakKodu={vak}", "title": title,
                        "employer": employer,
                        "tags": [t for t in (f"müsabiqə {campaign['kind']} növü" if campaign["kind"] else None,
                                             f"{m.group(1)} yer" if m else None) if t] or None,
                        "posted": campaign["announced"].isoformat() if campaign["announced"] else None,
                        "closes": campaign["closes"].isoformat()})
    return out


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    today = today or datetime.datetime.now(BAKU).date()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(CAMPAIGNS)
    found = campaigns(page) if code == 200 else []
    if not found:
        READER.die(f"{CAMPAIGNS}: HTTP {code}, no campaign read -- a misreading, not an empty board.")
    n = dict.fromkeys(("campaigns", "open", "broken", "posts", "repeated", "asked", "emitted"), 0)
    chosen = []
    for c in found:
        if c is None:
            n["broken"] += 1
            continue
        n["campaigns"] += 1
        if c["closes"] >= today:
            n["open"] += 1
        if (c["closes"] >= today or a.closed) and len(chosen) < a.campaigns:
            chosen.append(c)
    seen = set()
    for c in chosen:
        code, page = get(POSTS + c["id"])
        rows = posts(page, c) if code == 200 else []
        if not rows:
            n["broken"] += 1
            READER.note(f"campaign {c['id']}: HTTP {code}, no post read.")
            continue
        for r in rows:
            n["posts"] += 1
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if not _adverts.wanted(" ".join(filter(None, (r["title"], r["employer"]))), a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
    READER.note(f"{n['campaigns']} campaign(s) listed, {n['open']} with intake open on {today.isoformat()}; "
                f"{len(chosen)} read" + (" (closed ones included, --closed)" if a.closed else "")
                + f", {n['posts']} post(s); {n['repeated']} met twice"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} block(s), page(s) or post(s) that do not read; **{n['emitted']} post(s) emitted**.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="DİM (exidmet.dim.gov.az), Azerbaijan's civil service competitions whose "
                                            "intake is open.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the posts of the open campaigns")
    s.add_argument("--query", action="append", default=[],
                   help="emit only posts whose title or State body carries these words; may be repeated")
    s.add_argument("--closed", action="store_true", help="read the newest campaigns even when their intake has ended")
    s.add_argument("--campaigns", type=int, default=4, help="read at most N campaigns (4)")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
