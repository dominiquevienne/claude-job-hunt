#!/usr/bin/env python3
"""Eritrea Job Search (`eritreajobsearch.com`, a node of the `*jobsearch.com` network operated from India): the only host naming Eritrea that publishes a list — «468 Jobs Available» in its own counter — read by the site's own per-page form (`?jobs_ppp=384`, its largest option) and its pager, the advert's JobPosting; and a SUSPICION FLAG on every row, because the adverts bear the marks of fabrication and nobody has established it either way (#549, the owner's decision: «pourquoi les écarter ?»).

  eritreajobsearch.py jobs [--host er|sz|ls|tn|sd|zw|mz|gm|lr] [--per-page 384]
  eritreajobsearch.py ad --url https://<node>/job/<slug>/

OTHER NODES OF THE SAME GENERATOR (#1581, #1564, 2026-12-08; #1891, #1906, 2026-12-09): `tunisiajobsearch.com`
(`/job-vacancy-tunisia/`, TN), `sudanjobsearch.com` (`/job-vacancy-in-sudan/` — with
«in», as its home page links it, SD), `zimbabwejobsearch.com` (`/job-vacancy-in-zimbabwe/`,
ZW, #1910), `mozambiquejobsearch.com` (`/job-vacancy-mozambique/`, MZ, #1917),
`gambiajobsearch.com` (`/job-vacancy-gambia/`, GM, #2719, 2026-12-22),
`liberiajobsearch.com` (`/job-vacancy-in-liberia/` — with «in», as its home page links it, LR, #2764, 2026-12-23),
`eswatinijobsearch.com`
(`/job-vacancy-eswatini/`, SZ) and `lesothojobsearch.com` (`/job-vacancy-lesotho/`, LS)
answer the same template — the counter, the `article.job-grid` cards, the `jobs_ppp`
form, the pager — and are in `BOARDS`. Their rows carry the SAME suspicion flag, named as
inherited from the generator: the marks were consigned on the Eritrean node, and what was
seen on each node is written in its own card. `--host` picks the node; `ad --url` picks it
from the address.

THE SIGNS, CONSIGNED WITHOUT VERDICT (13.09 and 21.09.2026): titles at one
template «<role> Job Vacancy in <town>, Eritrea – <sector>»; international
employers (Deloitte, Huawei Technologies) placed in border towns (Zalambessa,
Dekemhare); salaries printed in SSP (South Sudanese pound) while the
JobPosting says `currency: Nfk`; a generated «Company Overview» in every
advert; one to six views each; no application route — «Please Register here
as Candidate to apply», a paid «Pricing» page; the network's own contacts
(+91) on every page. **Every row carries `source_signals` with the date and
these marks**; the measurement that would settle it — an employer confirming
or denying one advert — has not been made.

THE RULES (2026-09-21): `User-agent: *` refuses the WooCommerce internals and
`add-to-cart` queries; `/job-vacancy-eritrea/`, `/job/<slug>/` and the
`jobs_ppp` query are open; no Crawl-delay; 2 s between requests are ours.

THE ROUTE, MEASURED 2026-09-21 09:16–09:17 UTC, the declared client:
`/job-vacancy-eritrea/` 200 (230 KB) — ten `article.job-grid.post-<id>` cards
(title, `/job/<slug>/`, `.job-location`, `.type-job`, views), a pager to
`/page/47/`, the site's counter `.job-count-number` **468** («Total Active
Jobs in Eritrea … Jobs Available»; 456 on 2026-09-13); the page's own
per-page form (`GET ?jobs_ppp=12|24|48|96|192|384|-1`): `?jobs_ppp=384` 200
(875 KB), 384 cards, a pager to `/page/2/?jobs_ppp=384`. The advert
(`/job/<slug>/`, 148 KB): a JobPosting — `title`, `datePosted`,
`validThrough`, `hiringOrganization.name`, `jobLocation.address`,
`baseSalary` (currency Nfk, min/max), `description` (entity-escaped) — and
the page's labelled paragraphs; **an unknown slug answers 200 with the
LISTING page** (no JobPosting, the counter present) — exit 3. The same
salary line «SSP 1,500,000 – SSP 2,500,000 per annum» sits in the attorney's
and the network engineer's adverts alike.

WITHHELD: the network's e-mail addresses and telephones (scrubbed wherever
they appear), the registration link; `contacts_withheld` (with its witness `withheld_fields`) only when a marker says a contact was withheld (#1321).
Country ER on every row.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import _withheld  # #1812: the phone pattern's bounds, shared
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

# node -> (board key, host, listing path, country); only nodes EXERCISED are listed.
BOARDS = {
    "er": ("eritreajobsearch", "eritreajobsearch.com", "/job-vacancy-eritrea/", "ER"),
    "sz": ("eswatinijobsearch", "eswatinijobsearch.com", "/job-vacancy-eswatini/", "SZ"),
    "ls": ("lesothojobsearch", "lesothojobsearch.com", "/job-vacancy-lesotho/", "LS"),
    "tn": ("tunisiajobsearch", "tunisiajobsearch.com", "/job-vacancy-tunisia/", "TN"),
    "sd": ("sudanjobsearch", "sudanjobsearch.com", "/job-vacancy-in-sudan/", "SD"),
    "zw": ("zimbabwejobsearch", "zimbabwejobsearch.com", "/job-vacancy-in-zimbabwe/", "ZW"),
    "mz": ("mozambiquejobsearch", "mozambiquejobsearch.com", "/job-vacancy-mozambique/", "MZ"),
    "gm": ("gambiajobsearch", "gambiajobsearch.com", "/job-vacancy-gambia/", "GM"),
    "lr": ("liberiajobsearch", "liberiajobsearch.com", "/job-vacancy-in-liberia/", "LR"),
}
BOARD, HOST, COUNTRY = "eritreajobsearch", "eritreajobsearch.com", "ER"
BASE = f"https://{HOST}"
LISTING = BASE + "/job-vacancy-eritrea/"
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
PER_PAGE_OPTIONS = (12, 24, 48, 96, 192, 384)
MAX_PAGES = 200
ER_SIGNALS = ["fabrication-suspected (2026-09-21): titles at one template, international employers in border towns, salaries in a foreign currency (SSP) against a JobPosting in Nfk, a generated company overview in every advert, no application route — consigned in #549, not established"]
SIGNALS = list(ER_SIGNALS)


NODE_SIGNALS = {
    "sz": ["fabrication-suspected (2026-12-08): the generator and template of eritreajobsearch.com (#549); 544 of 623 titles at one template «<role> Job Vacancy in <town>, Eswatini – <sector>»; the advert read printed «SSP 30,000 – 45,000 per month» (South Sudanese pound) against a JobPosting currency `L` — consigned in #1581, not established"],
    "mz": ["fabrication-suspected (2026-12-09): the generator and template of eritreajobsearch.com (#549); 350 of 424 titles at one template «<role> Job Vacancy in <town>, Mozambique – <sector>»; the advert read printed «800,000 – 1,200,000 SSP per month» (South Sudanese pound) against a JobPosting currency `MT` — consigned in #1917, not established"],
    "zw": ["fabrication-suspected (2026-12-09): the generator and template of eritreajobsearch.com (#549); 353 of 567 titles at one template «<role> Job Vacancy in <town>, Zimbabwe – <sector>»; the advert read printed «SSP 300,000 – 500,000 per month» (South Sudanese pound) against a JobPosting currency `ZWD` — consigned in #1910, not established"],
    "sd": ["fabrication-suspected (2026-12-09): the generator and template of eritreajobsearch.com (#549); 592 of 671 titles at one template «<role> Job Vacancy in <town>, Sudan – <sector>»; the advert read printed «150,000 – 250,000 SSP per month» (South Sudanese pound) against a JobPosting currency `SDG` — consigned in #1906, not established"],
    "tn": ["fabrication-suspected (2026-12-09): the generator and template of eritreajobsearch.com (#549); 543 of 655 titles at one template «<role> Job Vacancy in <town>, Tunisia – <sector>»; the advert read printed «2500 – 3500 SSP per month» (South Sudanese pound) against a JobPosting currency `د.ت` — consigned in #1891, not established"],
    "gm": ["fabrication-suspected (2026-12-22): the generator and template of eritreajobsearch.com (#549); 484 of 546 titles at one template «<role> Job Vacancy in <town>, Gambia – <sector>»; the advert read printed «SSP 15,000 – SSP 25,000 per month» (South Sudanese pound) against a JobPosting currency `D` — consigned in #2719, not established"],
    "lr": ["fabrication-suspected (2026-12-23): the generator and template of eritreajobsearch.com (#549); 627 of 736 titles at one template «<role> Job Vacancy in <town>, Liberia – <sector>»; the advert read printed «45,000 SSP – 70,000 SSP per month» (South Sudanese pound) on a Liberian advert — consigned in #2764, not established"],
    "ls": ["fabrication-suspected (2026-12-08): the generator and template of eritreajobsearch.com (#549); 439 of 510 titles at one template «<role> Job Vacancy in <town>, Lesotho – <sector>»; the advert read printed «SSP 250,000 – 350,000 per month» (South Sudanese pound) against a JobPosting currency `L` — consigned in #1564, not established"],
}


def node_signals(node):
    return list(ER_SIGNALS if node == "er" else NODE_SIGNALS[node])


def use_board(node):
    """Point the module at one node of the table — host, listing, pager, signals."""
    global BOARD, HOST, COUNTRY, BASE, LISTING, NEXT_RE, SIGNALS, _PACE
    if node not in BOARDS:
        die(f"--host {node!r}: not a node this adapter has exercised — {', '.join(BOARDS)}")
    old = HOST
    BOARD, HOST, path, COUNTRY = BOARDS[node]
    BASE = f"https://{HOST}"
    LISTING = BASE + path
    NEXT_RE = re.compile(r'href="(' + re.escape(LISTING) + r'page/(\d+)/[^"]*)"')
    SIGNALS = node_signals(node)
    if HOST != old:
        _PACE = Pace(HOST, own=2.0)

COUNT_RE = re.compile(r'class="job-count-number">\s*([\d,]+)\s*<')
CARD_RE = re.compile(r'<article class="map-item job-grid post-(?P<id>\d+)[^"]*"(?P<attrs>[^>]*)>(?P<body>.*?)</article>', re.S)
TITLE_RE = re.compile(r'<h2 class="job-title"><a href="(?P<url>[^"]+)"[^>]*>(?P<title>.*?)</a>', re.S)
LOC_RE = re.compile(r'<div class="job-location">(.*?)</div>', re.S)
TYPE_RE = re.compile(r'<a class="type-job"[^>]*>(.*?)</a>', re.S)
VIEWS_RE = re.compile(r'class="job-views">\s*[^\d<]*(\d+)\s*views')
NEXT_RE = re.compile(r'href="(https://eritreajobsearch\.com/job-vacancy-eritrea/page/(\d+)/[^"]*)"')
DESC_RE = re.compile(r'<div class="job-detail-description">\s*<h3 class="title">[^<]*</h3>(?P<body>.*?)(?=<div class="job-detail-(?!description)|<aside|<div class="sidebar)', re.S)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\+?\d[\d\s().\-]{7,}\d", not_after="$€", seven=True)
_PACE = Pace(HOST, own=2.0)


# #1398 T5 lot 3: what a `jobs` run must produce to count as working — the three keys were
# filled on every one of the 483 records this command emitted in the suite on 2026-12-06.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD}] {msg}", file=sys.stderr)


def th(n):
    return f"{n:,}".replace(",", " ")


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    """(status, body) — this host only, the guard first, 2 s apart."""
    parts = urllib.parse.urlsplit(url)
    if parts.netloc.lower() != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def plain(s):
    """A JobPosting string the site escaped TWICE («Banking &amp;#038; Finance», 2026-12-09):
    unescaped until it stops changing, three passes at most."""
    for _ in range(3):
        t = htmlmod.unescape(s) if isinstance(s, str) else s
        if t == s:
            break
        s = t
    return s


def text(markup):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", markup or "", flags=re.S)
    t = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h[1-6]>|</tr>", "\n", t)
    t = re.sub(r"</?(?:b|strong|em|i|u|a|span|font)\b[^>]*>", "", t)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines() if l.strip()).strip() or None


def scrub(s):
    if not s:
        return None
    s = MAIL_RE.sub("[e-mail withheld]", s)
    return PHONE_RE.sub("[telephone withheld]", s).strip() or None


def status_of(st, url):
    if st == 404:
        die(f"{url}: HTTP 404", EXIT_GONE)
    if st in (403, 429):
        die(f"{url}: HTTP {st} — the operator answering directly; stopped, no retry, no other agent, no browser (robots-policy.md).", EXIT_REFUSED)
    if st != 200:
        die(f"{url}: HTTP {st}", EXIT_PARTIAL)


def parse_listing(body):
    """(stated, cards, next_url) — stated from the site's own counter (None when absent), next_url the pager's next page or None."""
    m = COUNT_RE.search(body or "")
    stated = int(m.group(1).replace(",", "")) if m else None
    cards = []
    for c in CARD_RE.finditer(body or ""):
        t = TITLE_RE.search(c.group("body"))
        if not t:
            continue
        loc, typ, views = LOC_RE.search(c.group("body")), TYPE_RE.search(c.group("body")), VIEWS_RE.search(c.group("body"))
        cards.append({"id": c.group("id"), "url": t.group("url"), "title": text(t.group("title")), "place": text(loc.group(1)) if loc else None,
                      "kind": text(typ.group(1)) if typ else None, "views": int(views.group(1)) if views else None})
    return stated, cards, None


def next_of(body, page):
    for url, n in NEXT_RE.findall(body or ""):
        if int(n) == page + 1:
            return htmlmod.unescape(url)
    return None


def row(c):
    slug = urllib.parse.urlsplit(c["url"]).path.strip("/").split("/")[-1]
    return {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{c['id']}", "id": c["id"], "url": c["url"], "slug": slug,
            "title": c["title"], "place": c["place"], "kind": c["kind"], "views": c["views"],
            "source_signals": list(SIGNALS),}


def cmd_jobs(a):
    use_board(getattr(a, "host", None) or "er")
    if a.per_page not in PER_PAGE_OPTIONS:
        die(f"--per-page {a.per_page}: not one of the form's own options {PER_PAGE_OPTIONS}")
    seen, out, stated, page = set(), [], None, 1
    url = f"{LISTING}?jobs_ppp={a.per_page}"
    while page <= MAX_PAGES:
        st, body = request(url)
        status_of(st, url)
        s, cards, _ = parse_listing(body)
        if page == 1:
            stated = s
            if not cards and urllib.parse.urlsplit(LISTING).path.strip("/") not in (body or ""):
                die(f"{url}: no card and no listing shell in the answer — not the listing, or the page changed shape.", EXIT_PARTIAL)
        new = 0
        for c in cards:
            if c["id"] not in seen:
                seen.add(c["id"])
                out.append(row(c))
                new += 1
        if page > 1 and new == 0 and cards:
            note(f"page {page}: only repeats — stopped.")
            break
        nxt = next_of(body, page)
        if not nxt or not cards:
            break
        url, page = nxt, page + 1
    for r in out:
        print(json.dumps(r, ensure_ascii=False))
    n = len(out)
    note(f"every row carries source_signals — {SIGNALS[0].split(':')[0]}; see #549.")
    if stated is None:
        note(f"{th(n)} emitted over {page} page(s) of {a.per_page} — the site's counter was not read.")
        sys.exit(EXIT_PARTIAL)
    if stated == n:
        note(f"{th(n)} emitted over {page} page(s) of {a.per_page} — the site states {th(stated)}: equal.")
    else:
        note(f"{th(n)} emitted over {page} page(s) of {a.per_page} — the site states {th(stated)}: {th(abs(stated - n))} " + ("short." if stated > n else "more emitted than stated."))
        if stated > n:
            sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    parts = urllib.parse.urlsplit(a.url)
    node = next((k for k, b in BOARDS.items() if b[1] == parts.netloc.lower()), None)
    if node:
        use_board(node)
    m = re.fullmatch(r"/job/([^/]+)/?", parts.path or "")
    if parts.netloc.lower() != HOST or not m or parts.query:
        die(f"{a.url!r}: not an advert address of a node this adapter has exercised (https://<{'|'.join(b[1] for b in BOARDS.values())}>/job/<slug>/)")
    slug = m.group(1)
    url = f"{BASE}/job/{slug}/"
    st, body = request(url)
    status_of(st, url)
    found = postings(body)
    if not found:
        if 'class="job-count-number"' in body or "Current Job Vacancies in" in body:
            die(f"{url}: the site answers its listing page (200, no JobPosting) for a slug it does not have — gone, or never an advert.", EXIT_GONE)
        die(f"{url}: no JobPosting in the page — not an advert, or the page changed shape.", EXIT_PARTIAL)
    p = found[0]
    sal = one(p.get("baseSalary"))
    val = one(sal.get("value"))
    addr = one(p.get("jobLocation")).get("address")
    dm = DESC_RE.search(body)
    desc = scrub(text(dm.group("body"))) if dm else scrub(text(htmlmod.unescape(label(p.get("description")) or "")))
    rec = {"source": BOARD, "country": COUNTRY, "ledger_id": f"{BOARD}:{slug}", "id": slug, "url": url,
           "title": plain(label(p.get("title"))), "company": plain(label(p.get("hiringOrganization"))),
           "place": plain(label(addr, "addressLocality") if isinstance(addr, (dict, list)) else label(addr)),
           "posted": label(p.get("datePosted")), "valid_through": label(p.get("validThrough")),
           "employment_type": label(p.get("employmentType")),
           "salary_currency_ldjson": label(sal.get("currency")), "salary_min_ldjson": label(val.get("minValue")), "salary_max_ldjson": label(val.get("maxValue")),
           "salary_as_written": (re.search(r"Salary:\s*([^\n]+)", desc or "") or [None, None])[1] if desc else None,
           "description": (desc or "")[:20000] or None,
           "source_signals": list(SIGNALS)}
    # #1321 : the declaration was a CONSTANT `True` on every record; it is now READ
    # off the markers `scrub` wrote in this record, through the one point.
    rec["withheld_fields"] = taken(rec) or None
    if withheld_a_contact(rec["withheld_fields"] or ()):
        rec["contacts_withheld"] = True
    print(json.dumps(rec, ensure_ascii=False))


def main(argv=None):
    p = argparse.ArgumentParser(description="Eritrea Job Search — the list by the site's own per-page form and pager to its stated counter, the advert's JobPosting, a suspicion flag on every row (#549).")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("jobs", help="the listing at ?jobs_ppp=N (the form's own options) and its pager; «N emitted — the site states M: equal/short»")
    s.add_argument("--host", default="er", help="the node: er (eritreajobsearch.com, default), sz (eswatinijobsearch.com), ls (lesothojobsearch.com), tn (tunisiajobsearch.com), sd (sudanjobsearch.com), zw (zimbabwejobsearch.com), mz (mozambiquejobsearch.com), gm (gambiajobsearch.com), lr (liberiajobsearch.com)")
    s.add_argument("--per-page", type=int, default=384, help="one of the form's own options: 12 24 48 96 192 384")
    s.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one advert by its address; JobPosting + the page's description, scrubbed")
    d.add_argument("--url", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
