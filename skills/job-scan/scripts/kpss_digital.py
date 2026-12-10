#!/usr/bin/env python3
"""KPSS Digital, Kadro Bul (`kpss.digital`, Turkey): an exam-preparation site that lists public-sector
recruitment notices and names the official source of each. Issue #2127.

  kpss_digital.py list [--limit N] [--max-age 60]

THE RULES (read 2026-12-10, comments included): `*` allows `/` and forbids `/api/`, `/arsiv/`, the
account pages and a few others; a comment says every AI crawler but Bytespider is allowed. No
`Crawl-delay`: 2 s is ours. The terms (`/terms-of-use`, read 13:14 UTC) write nothing on automated access
and forbid copying, distributing or using the contents without written permission: no notice text is
emitted.

THE ROUTE, AND WHY NO SCRIPT IS CALLED

`/kadro-bulucu/` states the figures and carries 40 of its 77 notices; «Daha fazla göster» loads the rest
by script. The same page tells a reader without JavaScript where the whole list is («Listenin tamamı için
hazır listelere bak»): four ready pages by status, civil servant, contract, worker, academic. Those links
are read from that sentence and walked. On 2026-12-10 the four held 68 open and 9 upcoming notices,
exactly the 77 stated. They also hold recently closed and cancelled ones, which the card marks.

THE RECORD: one row per NOTICE, `posts` being the number of posts it recruits for, None where the notice
states none. `opens` and `closes` are the application dates; `status` is the site's own, «open» or
«upcoming». A standing call («Sürekli başvuru») has no date. The notice's own page is opened for its
source («Kaynak») and its full list of provinces: `aggregated_from` is the source's host, `source_name` the
words the site uses.

NOT EMITTED, AND COUNTED: cancelled, closed, and corrections to an earlier notice («düzeltme»).
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
from _open import Open, add_max_age, today_utc
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, phone, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "kpss.digital"
BASE = f"https://{HOST}"
HOME = "/kadro-bulucu/"

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
REFUSALS = (401, 403, 429)    # the host refused: nothing more is asked of it in this run

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "places", "category", "posts", "education", "status",
        "opens", "closes", "posted", "aggregated_from", "source_name", "source_url", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")
YEARS = re.compile(r"(?:19|20)\d\d(?:\s*[-/]\s*\d{1,4}|\s+(?:19|20)\d\d){1,2}")    # «Bando 2026 2027», «2026-2027»: no telephone

CARD = re.compile(r'<article class="kb-kart kb-d-([a-z]+)" data-slug="([a-z0-9-]+)">(.*?)</article>', re.S)
READY = re.compile(r"<noscript><p[^>]*>[^<]*hazır listelere bak:(.*?)</noscript>", re.S)
MONTHS = {m: i for i, m in enumerate(("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos",
                                      "eylül", "ekim", "kasım", "aralık"), 1)}
A_DAY = re.compile(r"(\d{1,2}) (" + "|".join(MONTHS) + r")(?: (20\d\d))?", re.I)
CORRECTION = re.compile(r"\bdüzeltme", re.I)
STATUS = {"acik": "open", "yakinda": "upcoming"}
SHUT = {"kapandi": "closed", "iptal": "cancelled"}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[kpss_digital] {msg}", file=sys.stderr)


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
    """(code, body); code None when the connection itself failed: one lost page is counted, not the end of the run."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "tr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(title):
    """(title, what was actually taken out of it)"""
    took = []
    out = MAIL_RE.sub("[e-mail withheld]", title)
    if out != title:
        took.append("title:e-mail")
    done = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) or YEARS.fullmatch(m.group(0)) else "[telephone withheld]", out)
    if done != out:
        took.append("title:telephone")
    return done, took


def dates(s):
    """{"opens", "closes", "posted"} from the card's line: «7 Aralık – 10 Aralık 2026» (the first day takes the year of
    the second), «9 Kasım 2026 tarihinden itibaren» (no end), «Yayım: 19 Kasım 2026» (a publication day)."""
    got, year = [], None
    for d, m, y in reversed(A_DAY.findall(s or "")):
        year = int(y) if y else year
        try:
            got.insert(0, datetime.date(year, MONTHS[m.lower()], int(d)).isoformat())
        except (TypeError, ValueError):
            return {"opens": None, "closes": None, "posted": None}
    if len(got) == 2:
        return {"opens": got[0], "closes": got[1], "posted": None}
    one = got[0] if len(got) == 1 else None
    return {"opens": one if "itibaren" in (s or "") else None, "closes": None, "posted": one if (s or "").startswith("Yayım") else None}


def cards(page):
    out = []
    for status, slug, body in CARD.findall(page):
        def part(cls, tag):
            m = re.search(rf'<{tag} class="{cls}">(.*?)</{tag}>', body, re.S)
            return text(m.group(1)) or None if m else None
        title = re.search(r"<h3>(.*?)</h3>", body, re.S)
        posts = re.search(r"[\d.]+", part("kb-kont", "span") or "")
        plain = re.findall(r'<span class="kb-rz">(.*?)</span>', body, re.S)
        place = part("kb-rz kb-rz-il", "span")
        out.append({"slug": slug, "state": status, "title": text(title.group(1)) if title else "", "employer": part("kb-kurum", "p"),
                    "category": part("kb-rz kb-rz-kat", "span"), "education": text(plain[0]) if plain else None,
                    "places": re.sub(r" \+\d+$", "", place).split(", ") if place else None,
                    "posts": int(posts.group(0).replace(".", "")) if posts else None, **dates(part("kb-tarih", "span"))})
    return out


def notice(page):
    """The source and the provinces of a notice's own page; None when it names no source."""
    m = re.search(r'class="kb-meta">.*?Kaynak:\s*(.*?)</p>', page, re.S)
    if not m:
        return None
    link = re.search(r'href="([^"]+)"', m.group(1))
    url = htmlmod.unescape(link.group(1)) if link else None
    place = re.search(r"<dt>Görev yeri</dt><dd>(.*?)</dd>", page, re.S)
    return {"source_name": text(m.group(1)) or None, "source_url": url,
            "aggregated_from": urllib.parse.urlsplit(url).netloc.lower() or None if url else None,
            "places": [text(x) for x in re.findall(r"<a\b[^>]*>(.*?)</a>", place.group(1), re.S)] or None if place else None}


def stated(page):
    """(open, upcoming, listed) as the home page writes them; None for one that is not there."""
    def one(motif):
        m = re.search(motif, page)
        return int(m.group(1).replace(".", "")) if m else None
    return (one(r"<strong>([\d.]+)</strong><span>açık ilan</span>"), one(r"<strong>([\d.]+)</strong><span>yakında açılacak</span>"),
            one(r"<strong>([\d.]+)</strong> ilan listeleniyor"))


def cmd_list(a, get=None, today=None):
    get = get or fetch
    o = Open(today or today_utc(), max_age=a.max_age)
    code, home = get(BASE + HOME)
    first = cards(home) if code == 200 else []
    if not first:
        die(f"{BASE}{HOME}: HTTP {code}, no notice card read — the markup changed, or the page did not answer; "
            "a misreading, not an empty board.", EXIT_REFUSED if code in REFUSALS else EXIT_PARTIAL)
    n_open, n_soon, listed = stated(home)
    ready = READY.search(home)
    lists = list(dict.fromkeys(re.findall(r'href="(/kadro-bulucu/[a-z-]+/)"', ready.group(1)))) if ready else []
    unread = []
    if not lists:
        unread.append("the ready lists")
        note("the home page no longer names its ready lists: only the cards it carries are read, a PARTIAL. "
             "The rest comes from its script, which is not used.")
    found, seen, repeats, per, refused = [], set(), 0, [], None

    def take(got):
        nonlocal repeats
        for c in got:
            if c["slug"] in seen:
                repeats += 1
                continue
            seen.add(c["slug"])
            found.append(c)

    for path in lists:
        code, page = get(BASE + path)
        got = cards(page) if code == 200 else []
        if not got:
            unread.append(path)
            note(f"{path}: HTTP {code}, no notice card read — not read, named here")
            if code in REFUSALS:
                refused = code
                unread += lists[lists.index(path) + 1:]
                break
            continue
        per.append(f"{path.split('/')[2]} {len(got)}")
        take(got)
    only_home = sum(c["slug"] not in seen for c in first)
    take(first)

    current = sum(c["state"] in STATUS for c in found)
    why, kinds, empty, froms = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    emitted, limited, posts = 0, 0, 0
    for c in found:
        if c["state"] not in STATUS:
            why[SHUT.get(c["state"], f"of a status not known here, «{c['state']}»")] += 1
            continue
        if CORRECTION.search(c["title"]):
            why["correction to an earlier notice"] += 1
            continue
        if not c["title"]:
            why["without a title"] += 1
            unread.append(c["slug"])
            continue
        if not o.keep(c["closes"], c["posted"] or c["opens"]):
            continue
        if a.limit and emitted >= a.limit:
            limited += 1
            continue
        url = f"{BASE}/kadro-bulucu/ilan/{c['slug']}/"
        if not refused:
            code, page = get(url)
            refused = code if code in REFUSALS else None
        if refused:
            unread.append(c["slug"])
            continue
        more = notice(page) if code == 200 else None
        if more is None:
            unread.append(c["slug"])
            note(f"{url}: HTTP {code}, no source read on it — emitted from its card.")
            more = {}
        title, took = scrub(c["title"])
        rec = {**c, **more, "source": "kpss_digital", "country": "TR", "ledger_id": f"kpss_digital:{c['slug']}", "id": c["slug"],
               "url": url, "title": title, "status": STATUS[c["state"]], "places": more.get("places") or c["places"],
               "withheld_fields": took or None}
        if withheld_a_contact(took):
            rec["contacts_withheld"] = True
        for k in ("employer", "places", "posts", "education", "closes", "source_name"):
            empty[k] += rec.get(k) is None
        kinds[rec["status"]] += 1
        froms[rec.get("aggregated_from")] += 1
        posts += rec["posts"] or 0
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1

    note(f"{len(lists)} ready list(s) ({', '.join(per) or 'none read'}), {only_home} more on the home page, {repeats} repeat(s) counted once: "
         f"{current} open or upcoming against the {listed} the site lists ({n_open} open, {n_soon} upcoming)"
         f"{' — equal' if current == listed else ''}. **{emitted} emitted**: {kinds['open']} open, {kinds['upcoming']} upcoming, "
         f"{posts} posts where a number is stated.")
    note(o.said())
    note("Set aside by the site's own mark or title: " + (", ".join(f"{v} {k}" for k, v in why.most_common()) or "none") + ".")
    note(f"Without province {empty['places']}, number of posts {empty['posts']}, education {empty['education']}, closing day {empty['closes']}, "
         f"employer {empty['employer']}, source {empty['source_name']}. Sources named: "
         + (", ".join(f"{h or 'none'} {n}" for h, n in froms.most_common(6)) or "none")
         + (f", {len(froms) - 6} other host(s)" if len(froms) > 6 else "") + ". No id of theirs is established, so no `same_as`.")
    if refused:
        note(f"STOPPED: the host refused (HTTP {refused}). What was not read yet is not asked again, nor emitted.")
    if limited:
        note(f"STOPPED by --limit {a.limit}: {limited} notice(s) not opened.")
    if unread:
        note(f"{len(unread)} page(s) or card(s) not read: the count is a floor.")
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="KPSS Digital (Turkey): public recruitment notices, one row each, with the source it names.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="walk the ready lists and open each notice")
    s_.add_argument("--limit", type=int, help="emit at most N rows")
    add_max_age(s_)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
