#!/usr/bin/env python3
"""FPSC (`www.fpsc.gov.pk`, Pakistan): the Federal Public Service Commission -- the advertisements it lists
under «Jobs/ Advertisements» (section GR) and «Advertisements (MPT/ CSS)» (section CSS). Issue #2513.

  fpsc_pk.py list [--query "engineer"] [--limit N] [--all]

THE ROUTE: the root links the two sections (`/Jobs?section=GR`, `/Jobs?section=CSS`); those links are READ from the
root, never composed. Each section page is a Next.js page that SENDS ITS OWN DATA in its flight payload
(`self.__next_f.push(...)`): `initialJobs`, a list of advertisements with `id`, `title`, `category`, `date`,
`expiryDate` and a `description` linking the advertisement's PDF. That data is read here, as `data-page` is read
on an Inertia site (pilot, Q12 «a», 2026-12-29). The two sections carry the same items: they are counted once, by id.

WHAT THE PAGE SHOWS IS NOT WHAT IT SENDS. On 2026-12-29 both sections RENDERED «No active Jobs available in this
section.» while their data carried one advertisement (id 105, «Situation Vacant for the posts of QA Manager and
Procurement / Inventory Officer», 2026-12-18 to 2027-01-01, category «Others»). Every run says, per section,
whether the render says «No active Jobs» and how many items the data holds -- the user sees both, never one
for the other.

THE RECORD: the id, the title, the advertisement's PDF as the address (the section page when no PDF is linked),
`posted` (the item's `date`), `closes` (its `expiryDate`), the category and the section as tags, country PK. The
employer is not named by the data (FPSC recruits for federal bodies; the PDF names them): `employer` stays empty.
An item whose `expiryDate` is past is counted and not emitted, unless `--all`.

NOT READ: the advertisement PDFs (the Consolidated Advertisements, which list many posts each, are a separate
issue), the online application host `cp.fpsc.gov.pk`, results, syllabi, notices, and `test.fpsc.gov.pk`.

TLS: the server sends a wrong intermediate; `_tls.CHAINS` supplies the leaf's own issuer for this host only
(owner, Q100, 2026-12-27), and verification is untouched. Rules: `/robots.txt` is 404 (none, certain). Terms: the
only terms are the root's «Disclaimer», which says nothing on automated access (`no-clause`, 2026-12-29).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import urllib.parse

import _adverts

HOST = "www.fpsc.gov.pk"
SOURCE = "fpsc-pk"
ROOT = f"https://{HOST}/"
SECTIONS = ("GR", "CSS")
SECTION_LINK = re.compile(r'<a\b[^>]{0,400}?href="(/Jobs\?section=(GR|CSS))"')
FLIGHT = re.compile(r'(?s)<script>self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>')
NONE_RENDERED = "No active Jobs available in this section."
PDF = re.compile(r'href="([^"]{1,400}\.pdf)"', re.I)
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

READER = _adverts.Reader(SOURCE, HOST, own=2.0, lang="en-PK")


def sections(page):
    """`{section: absolute address}` of the two sections, as the root links them."""
    out = {}
    for path, name in SECTION_LINK.findall(page):
        out.setdefault(name, urllib.parse.urljoin(ROOT, html.unescape(path)))
    return out


def flight(page):
    """The page's flight payload, its chunks decoded and joined; `None` if a chunk does not decode."""
    try:
        return "".join(json.loads('"' + c + '"') for c in FLIGHT.findall(page))
    except ValueError:
        return None


def items(page):
    """The `initialJobs` the page sends, or `None` when the page carries none that reads."""
    data = flight(page)
    if data is None:
        return None
    key = '"initialJobs":'
    i = data.find(key)
    if i < 0:
        return None
    try:
        got, _ = json.JSONDecoder().raw_decode(data[i + len(key):])
    except ValueError:
        return None
    return got if isinstance(got, list) else None


def record(item, section, page_url):
    """One advertisement, or `None` when it lacks an id, a title or a dated `date`."""
    if not isinstance(item, dict):
        return None
    ident, title, when = item.get("id"), _adverts.text(html.unescape(str(item.get("title") or ""))), item.get("date")
    if ident is None or not title or not isinstance(when, str) or not DAY.match(when):
        return None
    closes = item.get("expiryDate") if isinstance(item.get("expiryDate"), str) and DAY.match(item["expiryDate"]) else None
    pdf = PDF.search(html.unescape(str(item.get("description") or "")))
    url = urllib.parse.urljoin(ROOT, pdf.group(1)) if pdf else page_url
    if urllib.parse.urlsplit(url).netloc not in (HOST, "fpsc.gov.pk"):
        url = page_url
    tags = [t for t in (_adverts.text(str(item.get("category") or "")), f"section {section}") if t]
    return {"source": SOURCE, "country": "PK", "id": str(ident), "ledger_id": f"{SOURCE}:{ident}", "url": url,
            "title": title, "employer": None, "posted": when, "closes": closes, "tags": tags}


def cmd_list(a, get=None, today=None):
    get = get or READER.get
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    if _adverts.empty_queries(a.query):
        READER.die(f"--query {_adverts.empty_queries(a.query)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    code, page = get(ROOT)
    found = sections(page) if code == 200 else {}
    if not found:
        READER.die(f"{ROOT}: HTTP {code}, neither advertisement section linked -- a misreading, not an empty board.")
    n = dict.fromkeys(("broken", "repeated", "expired", "asked", "emitted"), 0)
    said, seen = [], set()
    for name in SECTIONS:
        if name not in found:
            n["broken"] += 1
            said.append(f"section {name}: not linked by the root")
            continue
        url = found[name]
        code, page = get(url)
        got = items(page) if code == 200 else None
        if got is None:
            n["broken"] += 1
            said.append(f"section {name}: HTTP {code}, " + ("no data that reads" if code == 200 else "not read"))
            continue
        rendered = NONE_RENDERED in re.sub(r"(?s)<script\b.*?</script>", "", page)
        said.append(f"section {name}: the page renders " + ("«No active Jobs»" if rendered else "its list")
                    + f" and its data holds {len(got)} item(s)")
        for item in got:
            r = record(item, name, url)
            if r is None:
                n["broken"] += 1
                continue
            if r["id"] in seen:
                n["repeated"] += 1
                continue
            seen.add(r["id"])
            if r["closes"] and r["closes"] < today and not a.all:
                n["expired"] += 1
                continue
            if not _adverts.wanted(r["title"], a.query):
                n["asked"] += 1
                continue
            if a.limit and n["emitted"] >= a.limit:
                continue
            n["emitted"] += 1
            _adverts.emit(r)
    READER.note("; ".join(said) + f". {n['repeated']} met in both sections, {n['expired']} past their expiry"
                + (f", {n['asked']} not carrying the words asked for" if a.query else "")
                + f"; {n['broken']} item(s) or page(s) that do not read; **{n['emitted']} advertisement(s) emitted**. "
                + "The Consolidated Advertisement PDFs are NOT read.")
    if n["broken"]:
        sys.exit(_adverts.EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="FPSC (www.fpsc.gov.pk), Pakistan's Federal Public Service Commission: "
                                            "the advertisements its two sections send in their own page data.")
    s = p.add_subparsers(dest="cmd", required=True).add_parser("list", help="the advertisements of sections GR and CSS")
    s.add_argument("--query", action="append", default=[],
                   help="emit only advertisements whose title carries these words; may be repeated")
    s.add_argument("--limit", type=int, help="stop after N advertisements emitted")
    s.add_argument("--all", action="store_true", help="emit the ones past their expiry date too")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
