#!/usr/bin/env python3
"""Kuntarekry (`kuntarekry.fi`) — the recruitment service of Finland's municipalities and wellbeing-services counties, through the server-rendered job cards its own pages carry; the site's own «count» printed beside every walk; the contact person on every ad never leaves. Issue #373. **And Valtiolle (`valtiolle.fi`), the State's own board on the same template and the same operator, by `--host valtiolle` (#372).** And KirkkoRekry (`kirkkorekry.fi`), the Evangelical Lutheran Church's board, by `--host kirkkorekry` (#2130).

  kuntarekry.py search [--host valtiolle | kirkkorekry] [--filter <slug>] [--pages N] [--limit N]
  kuntarekry.py ad --url <https://kuntarekry.fi/fi/tyopaikat/<slug>-<key>/>      (the host is read off the address)

TWO HOSTS, ONE TEMPLATE. `--host` names the board — `kuntarekry` (the default) or `valtiolle`
— and everything below was read the same on both: the same `<job-card>` markup, the same
`<ip-pagination>`, the same `?view=count&format=json` counter, the same JobPosting with the
contact block on the ad. Valtiolle measured 2026-09-14 00:5x UTC: «count: 212», 24 cards a page
over 9 pages, no promoted card, the rules on the apex `valtiolle.fi` `*` Allow: / (the `www.`
host answers its home page to the rules request — an absence); the record's `source` and
`ledger_id` carry the board's key, and `ad --url` reads the board off the address.

THE ROUTE IS THE PAGE — a Lit web-components site whose LIST is rendered by the server:

  GET /fi/tyopaikat/?view=count&format=json     -> {"count": 1356}   — the site's own counter (what its `<job-counter>` asks)
  GET /fi/tyopaikat/                             -> 28 <job-card …> elements: 24 postings + 4 «Mainostetut» (is-promoted="true", repeated on every page); <ip-pagination current="1" total="57" next="/fi/tyopaikat/sivu2/">
  GET /fi/tyopaikat/sivu2/ … /sivuN/             -> the next pages
  GET /fi/tyopaikat/<slug>-<key>/                -> one posting: a JobPosting in JSON-LD, the text, and the contact person

A filter is a path segment the site itself links (`/fi/tyopaikat/espoo`, `/fi/tyopaikat/pirkanmaa`,
`/fi/tyopaikat/sairaanhoitajat-ja-terveydenhoitajat`, an organisation's slug…): `--filter espoo`
walks `/fi/tyopaikat/espoo/` and asks the counter for the same path. **The four promoted cards are
skipped by their own attribute** and every id is emitted once.

Measured 2026-09-13 23:5x UTC by the declared client: count 1 356, 57 pages of 24 (the last
short), page 2 answered `current="2"`; the rules (113 B) `*` Allow: /, two sitemaps that are HTML
pages, no Crawl-delay — 2 s is ours. **`--pages` defaults to 10** (240 rows) and the note says
the walk was bounded by request; 57 pages is a choice.

THE CARD carries the title, `profit-center` (the hiring unit — «Espoon kaupunki», «Saimaan
Tukipalvelut Oy»), `organisation-title` when the site sets one, the publication date and time,
the application deadline (`publication-end` + time, DD.M.YYYY), the site's own key (`job-key`,
e.g. ESPOO-03-1327-26) and id, the address. THE AD carries a JobPosting (title, hiringOrganization,
jobLocation, datePosted, validThrough, employmentType, baseSalary as free text in EUR — «Palkkaus
määräytyy KVTES … 2 312,36 e» — emitted as `salary_text`, never parsed into a number, unit not
stated) and the text. **The contact person — name, e-mail, telephone — is on every ad, in its
own block and often inside the text; the block is dropped and the text is scrubbed of e-mail
addresses and Finnish telephone numbers before it is emitted.**

**RE-MEASURED 2026-11-30 17:59 UTC (#1321).** The walk had returned «the site counts 1576 and the
first page carries no card»: the ordinary postings are now `<basic-job-card …>` (same attributes,
12 a page, 132 pages) and `<job-card is-promoted="true">` is kept for the four promoted ones only;
both are read, the promoted still skipped by their own attribute. The contact block is
`<ip-details title="Yhteystiedot">`, OUTSIDE the JobPosting, and it writes addresses as
`name(at)host.fi` — the scrub now strikes that form too. The block is READ, never emitted:
`withheld_fields` names what it held line by line (`contact:e-mail`, `contact:telephone`,
`contact:name`), with the scrub's markers and the JobPosting's `streetAddress`
(`premises:street`); `contacts_withheld` only when one of them reaches a person. The «Hae työpaikkaa» application
is the site's own form and is never touched.

**KIRKKOREKRY, `--host kirkkorekry` (#2130), measured 2026-12-10 13:16Z**: the same cards, pager and
counter («count: 54», 12 cards a page over 5 pages, `is-promoted` on one empty slot per page); rules
`*` Allow: / with two sitemaps. What its walk does that the two others do not (`SIFTED`):

- **an open application is not a vacancy** («Avoin haku - …», «Avoin työhakemus», «Avoin hakemus …»,
  «Avoin ilmoittautuminen papin virkaan …»: 8 of 54, open until 2026 to 2099). It is recognised by the
  first words of its title, counted apart and not emitted;
- a posting past its own deadline is counted and not emitted (`_open.py`, `--max-age`);
- the record adds `place` (the card's town tags), `region`, `employment_type`, `profession` and
  `closes` (the deadline as YYYY-MM-DD). A contact in a title is struck out and declared;
- a page that cannot be read leaves what was read before it, names the page and exits 6, and so does a
  walk that ends short of the site's count;
- `ad` leaves the description out: the parishes write names and telephones in it.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _open import MAX_AGE, Open, today_utc
from _ua import UA
from _withheld import lines, present, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

BOARDS = {"kuntarekry": "kuntarekry.fi", "valtiolle": "valtiolle.fi", "kirkkorekry": "kirkkorekry.fi"}   # one operator, one template — each host measured before it was listed
SIFTED = ("kirkkorekry",)   # the boards whose walk sets aside open applications and closed postings (#2130)
OPEN_APPLICATION_RE = re.compile(r"^\s*(?:avoin\s+(?:haku|hakemus|työhakemus|ilmoittautuminen)|öppen\s+ansökan)\b", re.I)
HOST = "kuntarekry.fi"
BASE = f"https://{HOST}"
LIST = f"{BASE}/fi/tyopaikat/"
PAGE_SIZE = 12   # 24 until the site moved its ordinary postings to `<basic-job-card>` (measured 2026-11-30)
# **2026-11-30: the site renders the ordinary postings as `<basic-job-card>` (12 a page) and keeps `<job-card>`
# for its promoted ones only** — read as `<job-card>` alone, the first page "carried no card" against a count of 1 576.
CARD_RE = re.compile(r"<(?:basic-)?job-card\b([^>]*)>", re.S)
PAGER_RE = re.compile(r'<ip-pagination\b([^>]*)>', re.S)
DETAIL_RE = re.compile(r"^https?://(?:www\.)?(kuntarekry|valtiolle|kirkkorekry)\.fi/fi/tyopaikat/([a-z0-9][a-z0-9.-]*-[a-z0-9-]+)/?$", re.I)
# `(at)` / `[at]` are how a municipality writes an address in its contact block («teppo.vuorenpaa(at)kouvola.fi») — an address all the same
MAIL_RE = re.compile(r"[\w.+-]+(?:@|\(at\)|\[at\])[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d.])(?:\+358|0)\s?\d{1,3}(?:[ -]?\d{2,4}){2,3}(?!\d)")   # a Finnish number in any of its spacings; a date (1.10.2026) never starts with 0 after a dot

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1398 T5: what a `search` run must produce to count as working — the three keys were
# filled on every one of the 102 records this command emitted in the suite on 2026-12-04.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kuntarekry] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def pace_for(host):
    if host not in _PACES:
        _PACES[host] = Pace(host, own=2.0)   # no Crawl-delay in either rules file; 2 s is ours
    return _PACES[host]


def board_of(name):
    """The board key → its host, or a clean exit naming the boards the script knows."""
    key = (name or "kuntarekry").strip().lower()
    if key not in BOARDS:
        die(f"--host {name!r}: the boards this script reads are {', '.join(BOARDS)} — each measured before it was listed")
    return key, BOARDS[key]


def request(url, accept="text/html,application/xhtml+xml"):
    gate(url)
    pace_for(urllib.parse.urlsplit(url).netloc).wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "fi"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    markup = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", markup or "")
    markup = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>|</dd>|</dt>|</tr>", "\n", markup)
    markup = re.sub(r"(?s)<[^>]+>", " ", markup)
    out = re.sub(r"[ \t  ]+", " ", htmlmod.unescape(markup))
    return re.sub(r"(?:\s*\n\s*)+", "\n", out).strip()


def th(n):
    return f"{n:,}".replace(",", " ")


def attrs(s):
    return {k: htmlmod.unescape(v) for k, v in re.findall(r'\s([a-z-]+)="([^"]*)"', s or "")}


def scrub(s):
    """No contact leaves: e-mail addresses and Finnish telephone numbers are struck from a text."""
    if not s:
        return s
    s = MAIL_RE.sub("[e-mail withheld]", s)
    return PHONE_RE.sub("[telephone withheld]", s)


def list_url(flt, page, host=HOST):
    base = f"https://{host}/fi/tyopaikat/" + (flt.strip("/") + "/" if flt else "")
    return base if page == 1 else f"{base}sivu{page}/"


def stated(flt, host=HOST):
    """The site's own counter — the JSON its `<job-counter>` asks for, on the same path as the walk."""
    code, body = request(list_url(flt, 1, host) + "?view=count&format=json", accept="application/json")
    if code != 200:
        return None
    try:
        d = json.loads(body)
    except ValueError:
        return None
    c = d.get("count") if isinstance(d, dict) else None
    return c if isinstance(c, int) else None


def pager(body):
    m = PAGER_RE.search(body or "")
    if not m:
        return None
    a = attrs(m.group(1))
    try:
        return int(a.get("current") or 0), int(a.get("total") or 0)
    except ValueError:
        return None


def iso(printed):
    """«5.1.2027 15:00» → `2027-01-05`; anything else → None."""
    m = re.match(r"(\d{1,2})\.(\d{1,2})\.(\d{4})\b", printed or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def more(rec, raw):
    """What a SIFTED board's record says besides the shared one, and its title without a contact."""
    a = attrs(raw)
    m = re.search(r"""\stags=(?:'([^']*)'|"([^"]*)")""", raw)
    try:
        towns = json.loads(htmlmod.unescape((m.group(1) or m.group(2) or "[]") if m else "[]"))
    except ValueError:
        towns = []
    rec["place"] = ", ".join(str(t) for t in towns) or None
    rec["region"], rec["employment_type"], rec["profession"] = (a.get(k) or None for k in ("region", "employment-type", "profession"))
    rec["closes"] = iso(rec["application_deadline"])
    rec["title"] = scrub(rec["title"])
    took = [f"title:{n}" for n in taken({"title": rec["title"]})]
    if took:
        rec["withheld_fields"] = took
    if withheld_a_contact(took):
        rec["contacts_withheld"] = True
    return rec


def cards(body, key="kuntarekry", host=HOST):
    """One record per `<job-card>` that is not promoted — the site marks its four «Mainostetut» cards itself."""
    out = []
    for m in CARD_RE.finditer(body or ""):
        a = attrs(m.group(1))
        if a.get("is-promoted") == "true":
            continue
        ident = a.get("job-id")
        if not ident:
            continue
        out.append({
            "source": key, "country": "FI", "ledger_id": f"{key}:{ident}", "id": ident,
            "key": a.get("job-key") or None,                          # the site's own key — ESPOO-03-1327-26
            "url": f"https://{host}" + a["url"] if a.get("url", "").startswith("/") else (a.get("url") or None),
            "title": a.get("title") or None,
            "employer": a.get("profit-center") or a.get("organisation-title") or None,   # the hiring unit as the card names it
            "organisation": a.get("organisation-title") or None,
            "posted": a.get("publication-date") or None,                                  # DD.M.YYYY as printed
            "application_deadline": (a.get("publication-end") + (" " + a["publication-end-time"] if a.get("publication-end-time") else "")).strip() if a.get("publication-end") else None,
            "language": "fi",
        })
        if key in SIFTED:
            more(out[-1], m.group(1))
    return out


def sifted(a, out, total, pageno, pages_total, where, unread, today):
    """The end of a SIFTED board's walk: what is emitted, what is set aside and why, the site's count beside them."""
    o = Open(today or today_utc(), max_age=MAX_AGE if getattr(a, "max_age", None) is None else a.max_age)
    applications = n = read = 0
    for r in out:
        if a.limit and n >= a.limit:
            break
        read += 1
        if OPEN_APPLICATION_RE.match(r["title"] or ""):
            applications += 1
        elif o.keep(r["closes"], iso(r["posted"])):
            print(json.dumps(r, ensure_ascii=False))
            n += 1
    stop = "--limit" if a.limit and n >= a.limit else "--pages" if a.pages and pageno >= a.pages and (pages_total or 0) > pageno else None
    short = 0 if stop or total is None else total - read
    empty = [k for k in ("title", "employer", "url", "closes", "place") if out and not any(r[k] for r in out)]
    note(f"**{n} emitted** from {read} posting(s) read over {pageno} page(s){f' of {pages_total}' if pages_total else ''} {where}; "
         + (f"the site counts {total}" if total is not None else "the site's counter gave no number")
         + (f", {short} more than read" if short > 0 else f", {-short} fewer than read" if short < 0 else "") + ". "
         + o.said() + f" {applications} open application(s), by the first words of the title: not vacancies, not emitted."
         + (f" Stopped by {stop}, the rest is not in this run." if stop else "")
         + (f" NOT READ: {unread}." if unread else " 0 page(s) unread.")
         + (f" NO CARD HAS: {', '.join(empty)} — the markup changed." if empty else ""))
    if unread or short > 0 or empty:
        sys.exit(EXIT_PARTIAL)


def cmd_search(a, today=None):
    key, host = board_of(getattr(a, "host", None))
    if key not in SIFTED and getattr(a, "max_age", None) is not None:
        die(f"--max-age is read for {', '.join(SIFTED)} only")
    total = stated(a.filter, host)
    where = f"({host}" + (f", {a.filter}" if a.filter else "") + ")"
    if total is None:
        note(f"the site's counter did not answer for {where} — the walk goes on without a witness.")
    out, seen, pageno = [], set(), 0
    pages_total = unread = None
    while True:
        pageno += 1
        url = list_url(a.filter, pageno, host)
        try:
            code, body = request(url)
        except SystemExit as e:
            if key not in SIFTED or not out or e.code != EXIT_BROKEN:
                raise
            code, body = None, ""   # no answer: the branch below names the page and keeps the rest
        if code == 404 and pageno > 1:
            pageno -= 1
            break
        pg = pager(body) if code == 200 else None
        if key in SIFTED and out and (not pg or pg[0] != pageno):
            unread = f"{url} (HTTP {code}) and what follows it"   # what was read before it is kept
            pageno -= 1
            break
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        if pg and pg[0] != pageno:
            die(f"{url}: asked for page {pageno}, the pager says current={pg[0]} — the page did not turn.", EXIT_PARTIAL)
        if pg:
            pages_total = pg[1]
        rows = cards(body, key, host)
        if pageno == 1 and not rows:
            if (total or 0) > 0:
                die(f"{url}: the site counts {total} and the first page carries no card — a reading fault, not an empty list.", EXIT_PARTIAL)
            note(f"no card on the first page and the site counts nothing {where}.")
            return
        new = 0
        for r in rows:
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            out.append(r)
            new += 1
        if new == 0 or (pages_total and pageno >= pages_total) or (total and len(out) >= total):
            break
        if a.pages and pageno >= a.pages:
            break
        if a.limit and len(out) >= a.limit and key not in SIFTED:   # there `--limit` counts what is emitted: `sifted` applies it
            break
    if key in SIFTED:
        return sifted(a, out, total, pageno, pages_total, where, unread, today)
    emitted = out[:a.limit] if a.limit else out
    for r in emitted:
        print(json.dumps(r, ensure_ascii=False))
    n = len(emitted)
    if total is None:
        note(f"{th(n)} emitted over {pageno} page(s){' of ' + str(pages_total) if pages_total else ''}; no count from the site.")
        return
    bounded = (a.pages and pageno >= a.pages and (pages_total or 0) > pageno) or (a.limit and a.limit < total)
    if bounded:
        note(f"{th(n)} emitted of the {th(total)} the site counts {where} — {pageno} of {pages_total or '?'} page(s) walked by request (--pages/--limit), not a shortfall.")
    elif n == total:
        note(f"{th(n)} emitted over {pageno} page(s), site counts {th(total)} {where} — equal.")
    else:
        note(f"{th(n)} emitted over {pageno} page(s), site counts {th(total)} {where} — {th(abs(total - n))} " + ("short" if total > n else "more emitted than the site counts") + ".")


def jsonld(body):
    for m in re.finditer(r'(?s)<script type="application/ld\+json">(.*?)</script>', body or ""):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            return d
    return None


# the contact block — `<ip-details … title="Yhteystiedot">` — is read, never emitted; its lines are classed by the scrub's own expressions.
# **Valtiolle titles the same block «Yhteystietomme»** (measured 2026-12-07, #1355): matched on «Yhteystiedot» alone, every
# Valtiolle ad dropped its contact block unread and declared nothing — the silent direction of #1321.
CONTACT_OPEN_RE = re.compile(r'<ip-details\b[^>]*\btitle="Yhteystie(?:dot|tomme)"[^>]*>', re.S)
DETAILS_RE = re.compile(r"</?ip-details\b[^>]*>", re.S)
STREET = {"premises:street": [("jobLocation", "address", "streetAddress")]}


def contact_block(body):
    """The witness names of what the dropped contact block held, one per line — a name alone reaches nobody."""
    m = CONTACT_OPEN_RE.search(body or "")
    if not m:
        return set()
    depth, end = 1, len(body)
    for t in DETAILS_RE.finditer(body, m.end()):
        depth += -1 if t.group(0).startswith("</") else 1
        if depth == 0:
            end = t.start()
            break
    return lines(text(body[m.end():end]).split("\n"), MAIL_RE, PHONE_RE)


def cmd_ad(a):
    m = DETAIL_RE.match((a.url or "").strip())
    if not m:
        die(f"{a.url}: not a posting address — expected https://<kuntarekry|valtiolle|kirkkorekry>.fi/fi/tyopaikat/<slug>-<key>/")
    board = m.group(1).lower()
    code, body = request(a.url)
    if code in (404, 410):
        die(f"{a.url}: HTTP {code}", EXIT_GONE)
    if code != 200:
        die(f"{a.url}: HTTP {code}. **A readable body is not an answer — the code decides.**")
    d = jsonld(body)
    jv = attrs((re.search(r"<job-view\b([^>]*)>", body) or [None, ""])[1])
    if not d and not jv.get("job-ext-id"):
        die(f"{a.url}: no JobPosting and no <job-view> on the page ({len(body)} characters) — not a posting, or the site changed.", EXIT_PARTIAL)
    d = d or {}
    loc = d.get("jobLocation") if isinstance(d.get("jobLocation"), dict) else {}
    addr = loc.get("address") if isinstance(loc.get("address"), dict) else {}
    sal = d.get("baseSalary") if isinstance(d.get("baseSalary"), dict) else {}
    key = jv.get("job-ext-id") or m.group(2).rsplit("-", 1)[-1]
    rec = {
        "source": board, "country": "FI", "ledger_id": f"{board}:key:{key}", "key": key, "url": a.url,
        "title": d.get("title") or jv.get("job-title") or None,
        "employer": d.get("hiringOrganization") if isinstance(d.get("hiringOrganization"), str) else (d.get("hiringOrganization") or {}).get("name"),
        "workplace": ", ".join(x for x in (addr.get("addressLocality"), addr.get("addressRegion")) if x) or None,
        "postal_code": str(addr["postalCode"]) if addr.get("postalCode") is not None else None,
        "posted": d.get("datePosted"), "application_deadline": d.get("validThrough"),
        "employment_type": d.get("employmentType"),
        "salary_text": scrub(sal.get("value")) if isinstance(sal.get("value"), str) else None,   # free text — «Palkkaus määräytyy KVTES …» — never parsed into a number
        "salary_currency": sal.get("currency") or None, "salary_unit_stated": False,
        "description": scrub(text(d.get("description") or ""))[:20000] or None,
        "language": "fi",
    }
    # the contact block (name, e-mail, telephone) is read and never emitted; the street of the JobPosting is not emitted
    rec["withheld_fields"] = sorted(set(taken(rec)) | set(present(d, STREET)) | contact_block(body)) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    if board in SIFTED:
        del rec["description"]   # names and telephones stand in its prose; a scrub does not see a name
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Kuntarekry — Finland's municipal recruitment service through the job cards its pages render; the site's own count beside every walk; no contact ever leaves. Issue #373.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="the open postings, 12 a page, 2 s apart, 10 pages unless told otherwise; --filter is a path segment the site itself links (espoo, pirkanmaa, sosiaaliala, an organisation's slug)")
    s.add_argument("--host", default="kuntarekry", help="the board: kuntarekry (default), valtiolle or kirkkorekry — one template")
    s.add_argument("--filter")
    s.add_argument("--pages", type=int, default=10)
    s.add_argument("--limit", type=int)
    s.add_argument("--max-age", type=int, help=f"kirkkorekry only: days since publication, for a posting without a deadline (default {MAX_AGE}; 0: no limit)")
    s.set_defaults(fn=cmd_search)
    d = sub.add_parser("ad", help="one posting — the JobPosting and the text, the contact person withheld")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
