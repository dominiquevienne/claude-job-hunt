#!/usr/bin/env python3
"""AfricaTalents network nodes (`www.emploi.<cc>`) — read over plain HTTP where a node serves us.

  africatalents.py jobs [--host cf] [--limit N]

ONE NETWORK, ONE NODE EXERCISED

`www.emploi.cf` is the Central African Republic's node of the network whose
siblings (`emploi-tg.md`, `emploi-cm.md`, `emploisenegal.md`, `emploi-ci.md`)
were read in a browser in September, the transport refusing a plain client.
**This node served the declared client on 2026-12-07**, so `BOARDS` holds it
alone; a sibling joins the table when it is EXERCISED over HTTP, never by
analogy.

THE RULES NAME OUR NEIGHBOURS, NOT US

`ClaudeBot` and `Claude-Web` get `Disallow: /`; `*` gets `Allow: /` with
`Content-Signal: search=yes,ai-train=no,use=reference`, and a second `*` group,
at the end of the file, writes **`Crawl-delay: 10`**, which `Pace` reads. `Claude-User` falls
under `*` (owner's decision of 2026-09-07); fetching an offer for the user who
asked is the `use=reference` the operator grants, and nothing is trained.

THE LIST STATES ITS TOTAL

`/recherche-jobs-centrafrique` writes «<span>62</span> Offres d'emploi trouvées»
and pages by `?page=N` from 0, 25 cards a page (2026-12-07). `jobs` reads pages
until the stated total is reached and reports what it read against it.

EACH CARD

`/offre-emploi-centrafrique/<slug>-<id>` (the id is the ledger key), the title,
the recruiter by name (`/recruteur/<n>`), «Niveau d´études requis», «Niveau
d'expérience», «Contrat proposé», «Région de», «Compétences clés», and
`<time datetime>`. The card's description excerpt is free text and goes through
the e-mail and telephone scrub; any marker is declared. The host's 10 s apply.

THE NODES, EXERCISED OVER HTTP ON 2026-12-08 (#1659–#1666)

`www.ethiopiawork.com` (ET, the English template: `/job-vacancies-search-ethiopia`,
«122 Job ads found», «Education level», «Proposed contract»…) serves the declared
client and the same rules file as `www.emploi.cf`; it is in `BOARDS`.
`www.emploiburkina.com` (BF) served its four pages once (00:20Z, «98 Offres
d'emploi trouvées»), then answered 403 on its second page at 00:22Z and on its
first at 00:35Z: not served steadily, so NOT in the table. Six
siblings — `emploi.ga`, `emploi.ma`, `ghanajob.com`, `liberiawork.com`,
`namijob.com`, `southsudanjob.com` — serve a 2 676-byte rules file and answer
the home page with an HTTP 403 of about 5.4 KB: they stay out, and they are
never probed further. None is a node of the `*jobsearch.com` network.

TWO MORE NODES, EXERCISED OVER HTTP ON 2026-12-26 (#2933, #2950)

`www.botswajob.com` (BW, the English template, «118 Job ads found», 08:05:13Z) and
`www.emploi.bi` (BI, the French template, «75 Offres d'emploi trouvées», 08:05:35Z) each
served their first list page to the declared client, 25 cards read in full by these very
patterns. At 02:51Z the same night the first had timed out and the second answered 503:
a node that failed once is said to fail, not dropped. Each has its own terms (§ 3), read
2026-12-25, so both are off until the user acknowledges them.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, taken, withheld_a_contact
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

BOARDS = {
    "cf": {"host": "www.emploi.cf", "list": "/recherche-jobs-centrafrique",
           "ad": "/offre-emploi-centrafrique/", "country": "CF", "key": "emploi-cf", "lang": "fr-FR,fr;q=0.9"},
    # #1662, exercised over HTTP 2026-12-08 00:20Z: «122 Job ads found» — the English template
    "et": {"host": "www.ethiopiawork.com", "list": "/job-vacancies-search-ethiopia",
           "ad": "/job-vacancies-ethiopia/", "country": "ET", "key": "ethiopiawork", "lang": "en"},
    # #2933, exercised over HTTP 2026-12-26 08:05:13Z: «118 Job ads found» — the English template;
    # Botswana's fixed lines have seven digits, so seven make a telephone here
    "bw": {"host": "www.botswajob.com", "list": "/job-vacancies-search-botswana",
           "ad": "/job-vacancies-botswana/", "country": "BW", "key": "botswajob", "lang": "en", "digits": 7},
    # #2950, exercised over HTTP 2026-12-26 08:05:35Z: «75 Offres d'emploi trouvées» — the French template
    "bi": {"host": "www.emploi.bi", "list": "/recherche-jobs-burundi",
           "ad": "/offre-emploi-burundi/", "country": "BI", "key": "emploi-bi", "lang": "fr-FR,fr;q=0.9"},
}
BOARD = dict(BOARDS["cf"], code="cf")

PAGE_SIZE = 25
STATED = re.compile(r"<span>\s*(\d+)\s*</span>\s*(?:Offres d.emploi trouv|Job ads found)")
CARD_SPLIT = '<div class="card card-job"'
# Most addresses end in `-<id>`, not all: «…-tax-compliance-officer-bamako» (2026-12-08) has
# none, and its slug is then the key.
TITLE = re.compile(r'(?s)<h3>\s*<a href="(/[^"/]+/([^"/?#]+))"[^>]*>(.*?)</a>')
TAIL_ID = re.compile(r"-(\d+)$")
COMPANY = re.compile(r'(?s)class="card-job-company company-name">(.*?)</a>')
DESC = re.compile(r'(?s)<div class="card-job-description">(.*?)<a href="#">')
FACT = re.compile(r"(?s)<li>\s*([^<:]+?)\s*:\s*<strong>(.*?)</strong>\s*</li>")
TIME = re.compile(r'<time datetime="(\d{4}-\d{2}-\d{2})"')
FACTS = {"Niveau d´études requis": "education", "Niveau d'études requis": "education",
         "Niveau d'expérience": "experience", "Contrat proposé": "contract",
         "Région de": "regions", "Compétences clés": "skills",
         # the English template (ethiopiawork.com)
         "Education level": "education", "Experience level": "experience", "Proposed contract": "contract",
         "Region of": "regions", "Key Skills": "skills"}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 8               # Central African numbers: eight digits, +236 before

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1536: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


REFUSED = {"board": "emploi-cf", "host": "www.emploi.cf", "by": "terms",
           "clause": "§ 3 «Code de bonne conduite»",
           "says": "ne pas recourir à l’utilisation de logiciels robot ou similaires",
           "means": "not to resort to robot software or the like",
           "note": "the sentence is in the rules a registered candidate accepts; the text does not say whether it "
                   "binds a reader without an account, so it is read strictly",
           "boards": {"www.emploi.cf": "emploi-cf", "emploi.cf": "emploi-cf",
                      "www.ethiopiawork.com": "ethiopiawork", "ethiopiawork.com": "ethiopiawork",
                      "www.botswajob.com": "botswajob", "botswajob.com": "botswajob",
                      "www.emploi.bi": "emploi-bi", "emploi.bi": "emploi-bi"},
           "words": {"www.ethiopiawork.com": {"clause": "the list of what users undertake", "says": "Not to use bots or alike", "means": "",
                                             "note": "the same list also says «Do not use the services of the Site for commercial purposes»",
                                             "at": "https://www.ethiopiawork.com/terms-conditions-use"},
                     "ethiopiawork.com": {"clause": "the list of what users undertake", "says": "Not to use bots or alike", "means": "",
                                             "note": "the same list also says «Do not use the services of the Site for commercial purposes»",
                                             "at": "https://www.ethiopiawork.com/terms-conditions-use"},
                     "www.botswajob.com": {"clause": "§ 3 «Conduct Rules»", "says": "Not to use bots or alike", "means": "", "read": "2026-12-25",
                                           "note": "the same list also says «Do not use the services of the Site for commercial purposes»",
                                           "at": "https://www.botswajob.com/terms-conditions-use"},
                     "botswajob.com": {"clause": "§ 3 «Conduct Rules»", "says": "Not to use bots or alike", "means": "", "read": "2026-12-25",
                                           "note": "the same list also says «Do not use the services of the Site for commercial purposes»",
                                           "at": "https://www.botswajob.com/terms-conditions-use"},
                     "www.emploi.bi": {"clause": "§ 3 «Code de bonne conduite»",
                                       "says": "ne pas recourir à l’utilisation de logiciels robot ou similaires",
                                       "means": "not to resort to robot software or the like", "read": "2026-12-25",
                                       "note": "the same list also says «ne pas utiliser les services du Site à des fins commerciales»",
                                       "at": "https://www.emploi.bi/conditions-generales-utilisation"},
                     "emploi.bi": {"clause": "§ 3 «Code de bonne conduite»",
                                       "says": "ne pas recourir à l’utilisation de logiciels robot ou similaires",
                                       "means": "not to resort to robot software or the like", "read": "2026-12-25",
                                       "note": "the same list also says «ne pas utiliser les services du Site à des fins commerciales»",
                                       "at": "https://www.emploi.bi/conditions-generales-utilisation"}},
           "at": "https://www.emploi.cf/conditions-generales-utilisation", "read": "2026-12-10"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[{BOARD['key']}] {msg}", file=sys.stderr)


def use_board(host):
    global BOARD
    h = (host or "cf").strip().lower()
    for k, b in BOARDS.items():
        if h in (k, b["host"], b["host"].replace("www.", "")):
            BOARD = dict(b, code=k)
            return BOARD
    die(f"--host {host!r}: not a node this adapter has exercised — " + ", ".join(f"{k} ({b['host']})" for k, b in BOARDS.items()))


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(REFUSED, parts.netloc)       # each site has its own terms, and its own sentence
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACERS = {}


def fetch(url):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACERS.setdefault(host, Pace(host, own=2.0)).wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml", "Accept-Language": BOARD.get("lang", "en")})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        try:
            body = decode_body(e.read(), e.headers)[0]
        except Exception:  # noqa: BLE001 - a refusal's body is only read for its title
            body = ""
        return e.code, body
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


# 2026-12-24 08:05Z: both nodes answered the list with HTTP 403 «Just a moment...» (Cloudflare's
# challenge) to our client. A challenge is said as one, never as an empty board, and never defeated.
CHALLENGE = re.compile(r"<title>\s*Just a moment\.\.\.\s*</title>|/cdn-cgi/challenge-platform/", re.I)


def refused(n, code, page):
    """What a page that did not answer 200 says to the user."""
    if CHALLENGE.search(page or ""):
        return (f"page {n}: HTTP {code}, a Cloudflare challenge page served to our client — not defeated; "
                f"what was not read is NOT READ, neither absent nor zero")
    return f"page {n}: HTTP {code}"


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < BOARD.get("digits", DIGITS_FOR_A_PHONE) or is_date(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s or ""))


def list_url(n):
    base = f"https://{BOARD['host']}{BOARD['list']}"
    return base if n == 0 else f"{base}?page={n}"


def cards_of(page):
    out = []
    for card in page.split(CARD_SPLIT)[1:]:
        t = TITLE.search(card)
        if not t:
            out.append(None)
            continue
        facts = {FACTS.get(text(k), None): text(v) for k, v in FACT.findall(card)}
        facts.pop(None, None)
        when = TIME.search(card)
        comp = COMPANY.search(card)
        desc = DESC.search(card)
        tail = TAIL_ID.search(t.group(2))
        aid = tail.group(1) if tail else t.group(2)
        rec = {
            "source": BOARD["key"], "country": BOARD["country"],
            "ledger_id": f"{BOARD['key']}:{aid}", "id": aid,
            "url": urllib.parse.urljoin(f"https://{BOARD['host']}/", t.group(1)),
            "title": text(t.group(3)) or None,
            "employer": text(comp.group(1)) or None if comp else None,
            "posted": when.group(1) if when else None,
            "education": facts.get("education"), "experience": facts.get("experience"),
            "contract": facts.get("contract"), "regions": facts.get("regions"), "skills": facts.get("skills"),
            "excerpt": scrub(text(desc.group(1))) or None if desc else None,
        }
        held = taken(rec)
        if held:
            rec["withheld_fields"] = held
            if withheld_a_contact(held):
                rec["contacts_withheld"] = True
        out.append(rec)
    return out


def cmd_jobs(a):
    use_board(a.host)
    seen, emitted, bad, n, stated, failed = set(), 0, 0, 0, None, None
    while True:
        url = list_url(n)
        code, page = fetch(url)
        if code != 200:
            failed = refused(n, code, page)
            if stated is None:
                die(f"{url}: {failed}.")
            break
        if stated is None:
            s = STATED.search(page)
            if not s:
                die(f"{url}: no «N Offres d'emploi trouvées» — the page changed; a misreading, not an empty board.",
                    EXIT_PARTIAL)
            stated = int(s.group(1))
        got = cards_of(page)
        if not got:
            failed = f"page {n}: no card"
            break
        for rec in got:
            if rec is None:
                bad += 1
                continue
            if rec["id"] in seen:
                continue
            seen.add(rec["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(rec, ensure_ascii=False))
            emitted += 1
        n += 1
        if n * PAGE_SIZE >= stated or (a.limit and emitted >= a.limit):
            break
    short = (stated or 0) - len(seen) if not a.limit else 0
    note(f"{n} page(s) read; the board states {stated}; {len(seen)} distinct, {emitted} emitted, {bad} unreadable"
         + (f"; FAILED at {failed}" if failed else "")
         + (f". **{short} fewer than the board states.**" if short > 0 else "."))
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad or short > 0:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Offers from the AfricaTalents network's nodes that serve a plain client.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every offer the node's list states, page by page")
    j.add_argument("--host", help="cf (default), et — a node this adapter has exercised, or its hostname")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
