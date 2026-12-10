#!/usr/bin/env python3
"""PerúTrabajos (`www.perutrabajos.com`, Peru): the calls its home page lists, mostly by public bodies,
each opened once. **One profile of a call = one row**; «Plazas disponibles: N» is a field, never a multiplier.

  perutrabajos.py list [--max-calls N] [--limit N]

THE RULES (#2022): `robots.txt` has one group, `*`, which refuses only `/institucion-organizaciones/`.
Every URL is guarded with `agents=("claude-user",)`. 2 s between requests.

THE ROUTE: the home page is the only list the site writes: no pager, no feed, no sitemap. It named 249
calls on 2026-12-09 and 2026-12-10, so the run line says «the N calls the home page lists», never «the
board». No call id is ever composed, though the ids have gaps. The home page also holds an old block of
«Convocatorias destacadas» in an HTML comment: comments are removed before anything is read.

THE CARD on the home page gives the body, the place and «Finaliza el DD/MM/YYYY» for the whole call. A
call already closed by its card is counted and not opened.

THE CALL PAGE holds one block per post, in one of two forms: «Plazas disponibles», «Departamento»,
«Salario», «Esta oferta finaliza el: 23 de diciembre del 2026»; or «Vacantes», «Lugar de trabajo»,
«Sueldo», «Plazo para postular: El 07, 10 y 11 de diciembre de 2026» (its LAST day is the closing date).
Each post closes by its own date; when a post writes none, the card's date stands and `closes_from` says
`call`. A post past its date is counted, never emitted.

ONE ROW IS ONE PROFILE. A call can hold hundreds of blocks (358 on call 79799). Most differ by title, salary,
place or academic profile, and are distinct vacancies. Blocks of one call that are identical in every one of
those fields, and in their date, are folded into one row: `positions` adds up what they declare,
`identical_posts` says how many there were, and `id`/`url` are the first one's. The run prints the calls,
the profiles and the blocks.

WHAT IS NEVER EMITTED: the requirements, the «¿Cómo postular?» text (it can hold an address), the
attachments («bases»). The academic profile («Nivel Académico») is emitted: it is what tells two blocks apart. The WhatsApp channel and `/publicar` are never asked.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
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
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.perutrabajos.com"
BASE = f"https://{HOST}"
HOME = BASE + "/"
CALL = re.compile(r'href="(https://www\.perutrabajos\.com/convocatoria-[^"]*?-(\d+)\.html)"')
MONTHS = {m: i for i, m in enumerate(("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
                                      "octubre", "noviembre", "diciembre"), 1)}
MONTHS["setiembre"] = 9               # the Peruvian spelling
LIMA = datetime.timezone(datetime.timedelta(hours=-5))      # no summer time

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "call_id", "url", "call_url", "title", "employer", "place", "place_in_post",
        "academic_profile", "positions", "identical_posts", "salary_as_shown", "closes", "closes_as_written", "closes_from")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[perutrabajos] {msg}", file=sys.stderr)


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
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "es-PE,es;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return None, ""


def visible(page):
    return re.sub(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1>", "", page)


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def a_date(s):
    """The LAST date written in `s`: «23/12/2026», «23 de diciembre del 2026», «El 07, 10 y 11 de diciembre de 2026»."""
    found = [(int(y), int(m), int(d)) for d, m, y in re.findall(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s or "")]
    found += [(int(y), MONTHS.get(m.lower(), 0), int(d))
              for d, m, y in re.findall(r"\b(\d{1,2})\s+de\s+([a-zA-Z]+)\s+del?\s+(\d{4})\b", s or "")]
    days = []
    for f in found:
        try:
            days.append(datetime.date(*f))
        except ValueError:
            pass
    return max(days) if days else None


def calls(home):
    """The calls of the home page, in its order; an unreadable card is None."""
    out = []
    for block in re.findall(r"<article\b.*?</article>", visible(home), re.S):
        u = CALL.search(block)
        if not u:
            out.append(None)
            continue
        head = re.search(r"</figure>\s*<p>(.*?)</p>", block, re.S)
        place = re.search(r'icon-location"></i>\s*<strong>(.*?)</strong>', block, re.S)
        end = re.search(r"Finaliza el ([^<]+)<", block)
        out.append({"url": u.group(1), "id": u.group(2), "employer": text(head.group(1)) or None if head else None,
                    "place": text(place.group(1)) or None if place else None, "closes": a_date(end.group(1)) if end else None,
                    "closes_as_written": text(end.group(1)) if end else None})
    return out


def posts(page):
    out = []
    for block in re.findall(r'<article class="info-conv">.*?</article>', visible(page), re.S):
        h = re.search(r'<h4>\s*<a href="([^"]*?-(\d+)\.html)"[^>]*>(.*?)</a>', block, re.S)
        if not h:
            out.append(None)
            continue
        f = {}
        for k, v in re.findall(r"<p[^>]*>\s*<(?:strong|span)>(.*?)</(?:strong|span)>(.*?)</p>", block, re.S):
            f.setdefault(text(k).rstrip(": ").lower(), text(v))
        n = re.match(r"\d+", f.get("plazas disponibles") or f.get("vacantes") or "")
        end = f.get("esta oferta finaliza el") or f.get("plazo para postular")
        out.append({"url": urllib.parse.urljoin(HOME, h.group(1)), "id": h.group(2), "title": text(h.group(3)) or None,
                    "positions": int(n.group(0)) if n else None, "place": f.get("departamento") or f.get("lugar de trabajo") or None,
                    "academic": f.get("nivel académico") or f.get("nivel de estudios") or None, "salary": f.get("salario") or f.get("sueldo") or None, "closes_as_written": end or None, "closes": a_date(end)})
    return out


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(LIMA).date()
    code, home = get(HOME)
    listed = calls(home) if code == 200 else []
    if not listed:
        die(f"{HOME}: HTTP {code}, no call — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    missed = sum(c is None for c in listed)
    todo = list({c["id"]: c for c in listed if c}.values())
    total, closed_calls, opened, unread = len(todo), 0, 0, []
    seen, emitted, declared, closed, by_call, undated = set(), 0, 0, 0, 0, 0
    with_rows, folded = 0, 0
    not_opened = 0
    for c in todo:
        if c["closes"] and c["closes"] < today:
            closed_calls += 1
            continue
        if (a.max_calls and opened >= a.max_calls) or (a.limit and emitted >= a.limit):
            not_opened += 1
            continue
        code, page = get(c["url"])
        opened += 1
        found = posts(page) if code == 200 else []
        if not found:
            unread.append(c["url"])
            note(f"{c['url']}: HTTP {code}, no post — not read, named here")
            continue
        profiles = {}
        for p in found:
            if p is None:
                missed += 1
                continue
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            k = (p["title"], p["place"], p["salary"], p["academic"], p["closes"])
            if k in profiles:
                first = profiles[k]
                first["same"] += 1
                if p["positions"] is not None:
                    first["positions"] = (first["positions"] or 0) + p["positions"]
            else:
                profiles[k] = dict(p, same=1)
        before = emitted
        for p in profiles.values():
            closes, src = (p["closes"], "post") if p["closes"] else (c["closes"], "call" if c["closes"] else None)
            if closes and closes < today:
                closed += p["same"]
                continue
            if a.limit and emitted >= a.limit:
                continue
            by_call += src == "call"
            undated += src is None
            declared += p["positions"] or 0
            rec = {"source": "perutrabajos", "country": "PE", "ledger_id": f"perutrabajos:{p['id']}", "id": p["id"], "call_id": c["id"],
                   "url": p["url"], "call_url": c["url"], "title": p["title"], "employer": c["employer"], "place": c["place"],
                   "place_in_post": p["place"], "academic_profile": p["academic"], "positions": p["positions"],
                   "identical_posts": p["same"], "salary_as_shown": p["salary"],
                   "closes": closes.isoformat() if closes else None,
                   "closes_as_written": p["closes_as_written"] if src == "post" else c["closes_as_written"], "closes_from": src}
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            folded += p["same"] - 1
        with_rows += emitted > before
    note(f"the home page lists {total} call(s), the only list the site writes: {opened} opened, {closed_calls} already closed and not "
         f"opened" + (f", {not_opened} not opened (--max-calls/--limit)" if not_opened else "") +
         f", {len(unread)} unread, {missed} block(s) that do not read. **{emitted} profile(s) emitted from {with_rows} "
         f"call(s)** ({emitted + folded} block(s), {folded} identical to another and folded) · {closed} block(s) closed, set aside · "
         f"{declared} position(s) declared; {by_call} take the call's date, {undated} have no date.")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="PerúTrabajos: the calls of the home page, each opened once, one row per open profile.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the home page's calls, 2 s apart (249 on 2026-12-10, about nine minutes)")
    s_.add_argument("--max-calls", type=int, help="open at most this many calls")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
