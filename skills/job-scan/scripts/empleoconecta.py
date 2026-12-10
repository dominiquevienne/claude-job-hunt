#!/usr/bin/env python3
"""EmpleoConecta (`empleoconecta.hn`, Honduras): the job board of the COHEP, the council of private enterprise. Issue #2134.

  empleoconecta.py list [--limit N] [--max-age DAYS]

THE RULES, read 2026-12-10: `robots.txt` refuses nothing; no terms of use are linked. 2 s between requests is ours.

THE ROUTE: the WordPress address the page itself declares (`rel="https://api.w.org/"`), posts newest first, 100 a page, and one
request for the towns, which are its categories. **Only six fields are asked for** (`_fields`): the employers are the site's user
accounts, so the whole record and the list of users are never requested. The name is the one each advert shows; when it is
«Empleo Conecta», the board posted for an employer it does not name, and `employer` is None.

**No closing date anywhere, and nothing is ever taken down**: 646 posts going back to June 2024 on 2026-12-10. An advert is
emitted up to `--max-age` days after its posting (60), and the walk stops at the first older one.

The text of the advert and the form to apply live on `www.careers-page.com`, which is not asked.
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
from _open import Open, add_max_age, day, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "empleoconecta.hn"
API = f"https://{HOST}/wp-json/wp/v2/"
TOWNS = API + "categories?per_page=100&_fields=id,name"
FIELDS = "id,date,link,title.rendered,categories,yoast_head_json.author"
PAGE_SIZE = 100
MAX_PAGES = 50
# categories that are not a town
BOARD = "empleo conecta"     # posted by the board itself: the employer is not said
NOWHERE = {"a nivel nacional", "sin categoría", "uncategorized"}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# a Honduran number: 8 digits, usually 4 and 4, with or without +504
PHONE_RE = phone(r"(?:(?:\+|00)504[\s\-]?)?[2-9]\d{3}[\s\-]?\d{4}")

EXIT_PARTIAL, EXIT_REFUSED, EXIT_UNKNOWN = 6, 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "places", "posted", "closes",
        "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_PARTIAL):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[empleoconecta] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    """(HTTP code, body, the total WordPress states in `X-WP-Total` or None)."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            said = r.headers.get("X-WP-Total") or ""
            return r.getcode(), decode_body(r.read(), r.headers)[0], int(said) if said.isdigit() else None
    except urllib.error.HTTPError as e:
        return e.code, "", None
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, "", None


def address(page):
    return f"{API}posts?per_page={PAGE_SIZE}&page={page}&orderby=date&order=desc&_fields={FIELDS}"


def rows_of(code, body):
    """The list of objects an answer holds, or None when it is not one."""
    try:
        d = json.loads(body) if code == 200 else None
    except ValueError:
        return None
    return d if isinstance(d, list) and all(isinstance(x, dict) for x in d) else None


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s if isinstance(s, str) else ""))).strip()


def scrub(s, where):
    """The text without an e-mail address or a telephone, and the names of what was struck."""
    took = []
    for rx, kind, mark in ((MAIL_RE, "e-mail", "[e-mail withheld]"), (PHONE_RE, "telephone", "[telephone withheld]")):
        s, n = rx.subn(mark, s)
        if n:
            took.append(f"{where}:{kind}")
    return s or None, took


def sub(d, key):
    v = d.get(key)
    return v if isinstance(v, dict) else {}


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or today_utc()
    o = Open(today, max_age=a.max_age)
    code, body, _ = get(TOWNS)
    got = rows_of(code, body)
    towns = {x.get("id"): text(x.get("name")) for x in got or ()}
    if not towns:
        note(f"{TOWNS}: HTTP {code}, the names of the towns were not read: `places` is empty on this run")
    n = dict.fromkeys(("emitted", "read", "broken", "repeats", "struck", "noplace", "noname"), 0)
    seen, total, page, ended = set(), None, 1, False
    full = lambda: bool(a.limit) and n["emitted"] >= a.limit
    while not ended and not full() and page <= MAX_PAGES:
        code, body, said = get(address(page))
        got = rows_of(code, body)
        if not got:
            die(f"{address(page)}: HTTP {code}, {len(body)} characters that are not a page of posts; the site states {said}. "
                + ("A misreading, not an empty board." if page == 1 else f"Pages 1 to {page - 1} were read."))
        total = said if total is None else total
        for x in got:
            if full():
                break
            n["read"] += 1
            posted, (title, took) = day(x.get("date")), scrub(text(sub(x, "title").get("rendered")), "title")
            url = x.get("link") or ""
            if not x.get("id") or not posted or not title or not url.startswith(f"https://{HOST}/"):
                n["broken"] += 1
                continue
            if x["id"] in seen:
                n["repeats"] += 1
                continue
            seen.add(x["id"])
            if not o.keep(None, posted):
                ended = True        # newest first: what follows is older still
                break
            employer, more = scrub(text(sub(x, "yoast_head_json").get("author")), "employer")
            took = took + more
            employer = None if (employer or "").lower() == BOARD else employer
            places = [towns[c] for c in x.get("categories") or () if towns.get(c) and towns[c].lower() not in NOWHERE]
            rec = {"source": "empleoconecta", "country": "HN", "ledger_id": f"empleoconecta:{x['id']}", "id": str(x["id"]), "url": url,
                   "title": title, "employer": employer, "places": places, "posted": posted.isoformat(), "closes": None}
            if took:
                rec["withheld_fields"] = took
                n["struck"] += 1
            if withheld_a_contact(took):
                rec["contacts_withheld"] = True
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False))
            n["emitted"] += 1
            n["noplace"] += not places
            n["noname"] += employer is None
        page += 1
        if len(got) < PAGE_SIZE or (total is not None and n["read"] >= total):
            break
    short = not ended and not full() and total is not None and n["read"] < total
    note(f"**{n['emitted']} emitted**, newest first, from {n['read']} post(s) read over {page - 1} page(s); the site states {total}, going back years. "
         + ("No closing date is ever written: " + (f"the walk stopped at the first advert posted more than {a.max_age} days ago (`--max-age`). " if ended
            else "every post read was emitted, whatever its age says. " if not a.max_age else "no post read was older than the limit. "))
         + f"{n['noname']} posted by the board itself, without the employer's name; {n['noplace']} without a town; {n['repeats']} repeat(s); {n['broken']} without an id, a date, a title or an address; {n['struck']} with a contact struck."
         + (f" Stopped by --limit {a.limit}, the rest was not asked." if full() else "")
         + (f" {total - n['read']} post(s) were not read." if short else ""))
    if n["broken"] or short or not towns:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="EmpleoConecta (Honduras): the COHEP's board, newest first, up to --max-age days old.")
    sub_ = p.add_subparsers(dest="cmd", required=True)
    s_ = sub_.add_parser("list", help="the posts, newest first, until the first one that is too old")
    s_.add_argument("--limit", type=int, help="emit at most N adverts (printed as a stop)")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
