#!/usr/bin/env python3
"""Africarrières (`africarrieres.com`) — a pan-African jobs-and-studies portal with one section per country, read on a section's own job list.

  africarrieres.py list --country CF|CG|DJ|MR|MU|NA|SN|SS|SZ|TD|TZ|ZW [--limit N]

ONE SECTION PER COUNTRY; THE SECTION COUNTS ITSELF

Each country has a section `/<country>/<lang>` and a job list
`/<country>/<lang>/emplois` that states its own count («1 offres trouvées»,
«1 jobs found») above the cards; each card links an offer page
`/<country>/<lang>/emplois/<slug>` that carries a full `JobPosting` (title,
`hiringOrganization`, `addressCountry`, `datePosted`, `validThrough`,
`employmentType`, description). The list is a Livewire component; its
filters are never posted: the unfiltered list is the list. Pagination, when
a section has more than one page, is followed by `?page=N` while the page
links it.

**Fifteen sections are exercised, so fifteen are declared.** Djibouti (`djibouti/fr`, «1 offres
trouvées», «Directeur Financier (H/F) – Fonds Souverain de Djibouti», AfricSearch, valid
through 2026-12-25) and Eswatini (`eswatini/en`, «1 jobs found», a World Health Organization
agreement), 2026-12-07 14:04–14:12 UTC; **Mauritania** (`mauritania/en`, the address linked
from the portal's own root), 2026-12-09 14:01:04Z: «2» stated, 2 read, 2 emitted; **Chad** (`chad/en`), **Namibia**
(`namibia/en`) and **South Sudan** (`south-sudan/en`), each read from the root by ab (#1961),
2026-12-09 15:11:51–15:13:43Z: 54, 50 and 2 stated, read and emitted — equal; **Tanzania**
(`tanzania/en`, from search results, linking its own `/emplois`; #1969), 15:20:53–15:21:46Z: 50
stated, read and emitted — equal; **Congo** (`congo/fr`, #2001), 2026-12-09: 39 of 39; **Zimbabwe**
(`zimbabwe/en`, #2027) and **Senegal** (`senegal/fr`, #2052), 2026-12-10 07:18:52–07:23:18Z: 108
and 143 stated, read and emitted — equal; **Central African Republic** (`central-african-republic/en`, #2709,
linked from the section's own guide page), 2026-12-22 10:22:36Z: «1» stated, read and emitted; **Sudan** (`sudan/en`, #2830, linked from the section's own guide
page), 2026-12-23 16:28:55Z: «2» stated, read and emitted; **Sierra Leone** (`sierra-leone/fr`) and **Niger** (`niger/en`), #2832,
each linked from a page of its own section a search returned, 16:33:47–16:34:04Z: «7» and «6» stated, read and emitted.
Other sections exist; `--section
<country>/<lang>` reads one, unexercised and undeclared.

THE WITNESS: the list's own «N offres trouvées / jobs found» against the
distinct offer addresses read, printed equal or by how much. An offer page
without a `JobPosting`, or whose `validThrough` is past, is counted and
named, not emitted.

THE RECORD: from the offer's `JobPosting` — title, employer, country,
place, posting and closing dates, employment type, the description with
e-mails and numbers withheld (#1238/#1321; a candidate kept only when it IS
a valid date, #1609). The portal's «Fiable» score and the comparison tool
are never used. THE RULES (8 155 B) open the sections to `*`; redirects are
re-gated (#1605).

Measured for #1540 (opened under #1369; the Eswatini instance under #1385).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
from _zero import empty_first_page
import _gated  # #1607

HOST = "africarrieres.com"
BASE = "https://africarrieres.com"
# the sections exercised — and so declared in `countries:` — on 2026-12-07
SECTIONS = {"CF": "central-african-republic/en", "SD": "sudan/en", "SL": "sierra-leone/fr", "NE": "niger/en", "CG": "congo/fr", "DJ": "djibouti/fr", "MR": "mauritania/en", "MU": "mauritius/en", "NA": "namibia/en", "SN": "senegal/fr", "SS": "south-sudan/en", "SZ": "eswatini/en", "TD": "chad/en", "TZ": "tanzania/en", "ZW": "zimbabwe/en"}
STATED_RE = re.compile(r"(\d[\d\s \xa0]*)\s+(?:offres?\s+trouv[ée]es?|jobs?\s+found)", re.I)

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d", seven=True)
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the four keys filled on the one
# offer of each section exercised on 2026-12-07 14:10 UTC.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[africarrieres] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def _allow(host, path):
    # Read at CALL time, so a bench that replaces `robots_allowed` reaches the handler.
    return robots_allowed(host, path)


def GatedRedirect():
    """A redirect is a NEW request: the guard is taken again on its target (#1605). The
    handler is the shared one (#1607): it ends on 7 (8 for an unknown) and follows 308."""
    return _gated.GatedRedirect(allow=_allow)


_OPENER = _gated.gated_opener(None, allow=_allow)
_PACE = Pace(HOST, own=1.0)   # no Crawl-delay written: the cadence is ours


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html", "Accept-Language": "fr,en;q=0.5"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def is_date(s):
    m = DATE_RE.fullmatch(s.strip())
    if not m:
        return False
    d, mo = (int(m.group(3)), int(m.group(2))) if m.group(1) else (int(m.group(4)), int(m.group(5)))
    return 1 <= d <= 31 and 1 <= mo <= 12


def scrub(s):
    """Contacts out of an employer's text, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def text(markup):
    t = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", htmlmod.unescape(markup or ""))
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def offer_links(body, section):
    """The offer addresses a list page links, in order — `comparer` (the comparison tool) excluded."""
    pat = re.compile(r'href="(' + re.escape(f"{BASE}/{section}/emplois/") + r'([a-z0-9][a-z0-9-]*))"')
    out = []
    for url, slug in pat.findall(body or ""):
        if slug != "comparer" and url not in out:
            out.append(url)
    return out


def record(url, p, section):
    org = p.get("hiringOrganization") or {}
    loc = p.get("jobLocation") or {}
    if isinstance(loc, list):
        loc = loc[0] if loc else {}
    addr = (loc.get("address") if isinstance(loc, dict) else None) or {}
    description, took = scrub(text(p.get("description")))
    slug = url.rstrip("/").rsplit("/", 1)[1]
    r = {
        "source": "africarrieres", "section": section,
        "country": (addr.get("addressCountry") if isinstance(addr, dict) else None),
        "ledger_id": f"africarrieres:{section.split('/')[0]}:{slug}", "id": slug, "url": url,
        "title": text(p.get("title")),
        "employer": text(org.get("name")) if isinstance(org, dict) else None,
        "place": text(addr.get("addressLocality")) if isinstance(addr, dict) else None,
        "employment_type": p.get("employmentType"),
        "posted": p.get("datePosted"),
        "closes": (p.get("validThrough") or "")[:10] or None,
        "description": description[:20000] if description else None,
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a):
    section = a.section or SECTIONS[a.country]
    today = dt.date.today().isoformat()
    first = f"{BASE}/{section}/emplois"
    urls, stated, page = [], None, 1
    while True:
        url = first if page == 1 else f"{first}?page={page}"
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL if page > 1 else EXIT_BROKEN)
        links = offer_links(body, section)
        if page == 1:
            m = STATED_RE.search(text(body) or "")
            stated = int(re.sub(r"\D", "", m.group(1))) if m else None
            if not links:
                if stated == 0:          # #2705: the page's own body, and exit 6 — a zero is not a count (#181)
                    die(empty_first_page("africarrieres", body, "offer", where=url).replace("[africarrieres] ", "", 1)
                        + " The list states «0».", EXIT_PARTIAL)
                die(f"{url}: HTTP 200, no offer link" + (f" while the list states {stated}" if stated else "")
                    + " — the page changed shape.", EXIT_PARTIAL)
        new = [u for u in links if u not in urls]
        if not new:
            break
        urls += new
        if f"page={page + 1}" not in body:
            break
        page += 1
    rows, missing, closed = [], [], []
    for url in urls:
        code, body = get(url)
        if code in (404, 410):
            missing.append(url)
            continue
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        found = [p for p in postings(body) if isinstance(p, dict)]
        if not found or not found[0].get("title"):
            missing.append(url)
            continue
        r = record(url, found[0], section)
        if r["closes"] and r["closes"] < today:
            closed.append(url)
            continue
        rows.append(r)
    for r in rows[:a.limit] if a.limit else rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"section {section}: {len(urls)} distinct offer address(es) over {page} page(s); "
         f"{len(missing)} without a JobPosting or gone, {len(closed)} closed (validThrough past), "
         f"**{len(rows)} emitted**" + (f", {a.limit} printed under --limit" if a.limit else "") + ".")
    if stated is None:
        note("the list states no «N offres trouvées / jobs found» — no witness this run.")
    elif stated == len(urls):
        note(f"{len(urls)} distinct offer(s) read, the list states {stated} — equal.")
    else:
        note(f"{len(urls)} distinct offer(s) read, the list states {stated} — {abs(stated - len(urls))} "
             + ("short" if stated > len(urls) else "more than it states") + ".")
    if urls and not rows and len(missing) == len(urls):
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Africarrières — a country section's own job list, each offer's JobPosting read; the list's «N found» is the witness.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every open offer of one country section")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--country", choices=sorted(SECTIONS), help="an exercised section: " + ", ".join(f"{k}={v}" for k, v in sorted(SECTIONS.items())))
    g.add_argument("--section", help="<country>/<lang>, a section not exercised by the adapter (undeclared)")
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.section and not re.fullmatch(r"[a-z-]+/[a-z]{2}", a.section):
        p.error("--section takes <country>/<lang>, e.g. benin/fr")
    a.fn(a)


if __name__ == "__main__":
    main()
