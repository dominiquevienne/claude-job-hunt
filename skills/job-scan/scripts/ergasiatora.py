#!/usr/bin/env python3
"""Ergasiatora (`ergasiatora.gr`, Greece): vacancies written up as short articles, from the public list that every
page of the site declares.

  ergasiatora.py list [--days 30] [--place Θεσσαλονίκη] [--word οδηγός]

THE RULES (#2248): `ClaudeBot` is refused, and `*`, which applies to Claude-User, leaves the list open. `/feed/` is
refused to everyone and is never asked for. The file also says `Content-Signal: search=yes, ai-train=no,
use=reference`: read under `shared/robots-policy.md`, it permits a title and a link, and nothing here is trained on.

THE ROUTE. The page `/aggelies-ergasias` declares its own list in its head (`rel="alternate"`, JSON): WordPress's
public one, with no key and no special header. It is asked for 100 articles at a time, in the category «Αγγελίες
Εργασίας» and since a date, with `_fields`: **the text and the writer's name are never sent to us**.

THE TAGS say the rest. «ΘΕΣΕΙΣ ΕΡΓΑΣΙΑΣ <place>» gives the place; the others name a trade, and sometimes the
employer, in one list that does not say which is which. So `tags` is emitted as written, and **no row
claims an employer**.

THE DATES. No article gives a last day, so a row has none. `--days` (30, 60 at most) counts from the posting.

NOT ADVERTS. News of recruitment («90 προσλήψεις τώρα») and notices of public contests share the category: they are
counted apart, from the words of the title or a second category of the site.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _site import declare
from _ua import UA
import _withheld
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "ergasiatora.gr"
API = f"https://{HOST}/wp-json/wp/v2/"
ADVERTS = 17                                   # «Αγγελίες Εργασίας»
NEWS = {18037, 9819, 18053, 18035}             # ΔΥΠΑ, news, economics, public contests
PER_PAGE = 100
MAX_DAYS = 60
PLACE = re.compile(r"^ΘΕΣΕΙΣ ΕΡΓΑΣΙΑΣ\s+(.+)$")
NOT_ADVERT = re.compile(r"\b(?:προσληψ\w+|προκηρυξ\w+|ασεπ|δυπα|οαεδ|επιδομα\w*|διαγωνισμ\w+)\b")

MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = _withheld.phone(r"(?:\+|00)?\d(?:[\s().-]?\d){8,13}")

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "places", "tags", "posted")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ergasiatora] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=3.0)


def fetch(url):
    """(code, body, the total the list states in `X-WP-Total`, or None). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            total = r.headers.get("X-WP-Total") or ""
            return r.getcode(), decode_body(r.read(), r.headers)[0], int(total) if total.isdigit() else None
    except urllib.error.HTTPError as e:
        return e.code, "", None
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, "", None


def text(s):
    s = re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip()
    return PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s)) or None


def plain(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("ς", "σ")


def rows_of(get, what, **query):
    """(the JSON list, the stated total), or (None, HTTP code)."""
    code, body, said = get(f"{API}{what}?" + urllib.parse.urlencode(query, safe=",:"))
    try:
        got = json.loads(body) if code == 200 else None
    except ValueError:
        got = None
    return (got, said) if isinstance(got, list) else (None, code)


def names(get, ids, known):
    """Add to `known` the names of the tags in `ids`. Returns how many stayed without a name."""
    ids = sorted(set(ids) - set(known))
    for k in range(0, len(ids), PER_PAGE):
        got, _ = rows_of(get, "tags", per_page=PER_PAGE, include=",".join(map(str, ids[k:k + PER_PAGE])), _fields="id,name")
        for t in got or []:
            if isinstance(t, dict) and t.get("id") and text(t.get("name")):
                known[t["id"]] = text(t["name"])
    return sum(i not in known for i in ids)


def record(p, known):
    tags = [known[t] for t in p.get("tags") or [] if t in known]
    return {"source": "ergasiatora", "country": "GR", "ledger_id": f"ergasiatora:{p['id']}", "id": str(p["id"]), "url": p["link"],
            "title": text(p["title"]["rendered"]), "places": [PLACE.match(t).group(1) for t in tags if PLACE.match(t)] or None,
            "tags": [t for t in tags if not PLACE.match(t)] or None, "posted": p["date"][:10]}


def readable(p):
    return (isinstance(p, dict) and p.get("id") and isinstance(p.get("title"), dict) and text(p["title"].get("rendered"))
            and str(p.get("link") or "").startswith(f"https://{HOST}/") and re.match(r"\d{4}-\d\d-\d\d", str(p.get("date") or "")))


def cmd_list(a, get=None, today=None):
    get, today = get or fetch, today or datetime.date.today()
    if not 1 <= a.days <= MAX_DAYS:
        die(f"--days goes from 1 to {MAX_DAYS}: no article gives its last day, and an older one is taken as closed.")
    since = (today - datetime.timedelta(days=a.days)).isoformat()
    known, seen, total, n, bad = {}, set(), None, 0, None
    emitted = news = other = repeats = unreadable = nameless = 0
    while True:
        n += 1
        got, said = rows_of(get, "posts", categories=ADVERTS, per_page=PER_PAGE, page=n, after=f"{since}T00:00:00", _fields="id,date,link,title,categories,tags")
        if got is None or (n == 1 and not got):
            if n == 1:
                die("the list gave no article: " + (f"HTTP {said}." if got is None else f"none since {since}, where this site posts several a day. "
                                                    "The route changed; a misreading, not an empty board."), EXIT_PARTIAL)
            bad = n
            note(f"page {n}: HTTP {said} — this page and those after it are unread.")
            break
        total = said if said is not None else total
        good = [p for p in got if readable(p)]
        unreadable += len(got) - len(good)
        nameless += names(get, [t for p in good for t in p.get("tags") or []], known)
        for p in good:
            if p["id"] in seen:
                repeats += 1
                continue
            seen.add(p["id"])
            rec = record(p, known)
            if NEWS & set(p.get("categories") or []) or NOT_ADVERT.search(plain(rec["title"])):
                news += 1
                continue
            if (a.place and not any(plain(a.place) in plain(x) for x in rec["places"] or [])) or (
                    a.word and plain(a.word) not in plain(" ".join([rec["title"]] + (rec["tags"] or [])))):
                other += 1
                continue
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False), flush=True)
            emitted += 1
        if len(got) < PER_PAGE or (total is not None and n * PER_PAGE >= total):
            break
    left = None if total is None or bad else max(0, total - len(seen) - unreadable)
    note(f"**{emitted} emitted** of {total if total is not None else 'an unstated number'} the list states since {since}, {len(seen)} distinct read over "
         f"{n} page(s). Set aside: {news} recruitment news or public contests, {other} outside the filters asked, {repeats} repeat(s). "
         f"{unreadable} article(s) unreadable, {nameless} tag(s) without a name, {f'every page from {bad} on unread' if bad else 'no page unread'}. "
         f"{f'{left} stated but not met. ' if left else ''}**No closing date is given, and the employer is at best one of the tags**: open each article first.")
    if bad or unreadable or nameless:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ergasiatora (Greece): vacancies written up as articles.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the recent vacancies, 100 a request; no article is opened")
    s_.add_argument("--days", type=int, default=30, help=f"posted in the last N days (30; {MAX_DAYS} at most)")
    s_.add_argument("--place", help="a place as the site tags it, in Greek: Αθήνα, Θεσσαλονίκη, Πάτρα")
    s_.add_argument("--word", help="a word of the title or of a tag, in Greek")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
