#!/usr/bin/env python3
"""Boletim Oficial de Cabo Verde (`boe.incv.cv`, Imprensa Nacional): the public service's competition notices,
«Anúncio de Concurso», read through the site's own GET search form. Issue #2707.

  gazette_cv.py list [--limit N]

THE OWNER'S DECISION (Q88, 2026-12-22, «oui»): a site's own search form that is GET, has no side effect and needs no
account counts as READING, and its address may be replayed. So the first request is exactly what the form at
`/Bulletins` («Filtrar resultados») sends when a reader picks only the act type «Anúncio de Concurso» (`IdxType=45`)
and the part «I1 - Administração Pública - concursos para cargos dirigentes ou para ingressos e acessos» (`Part=9`),
every other field left empty; then the same with «Anúncio de concurso urgente» (`IdxType=38`), a separate request
counted apart, its records marked `urgent: true` (the pilote, 2026-12-22: same nature, same form, Q88 covers it). The
pages after each are the result's own pager links (`/Bulletins?part=9&idxType=<t>&highlight=False&page=N&rows=15`).
A type the site answers with «Não existem Boletins Oficiais que correspondam aos critérios de pesquisa» is a stated
zero (the urgent type on 2026-12-22, in Part I1 and in every part alike). Nothing else is sent; no POST form is ever submitted.

THE RULES: `robots.txt` answers 404 (2026-12-22): no rules, for certain; no crawl delay, 2 s is ours. Claude-User.

THE TERMS («Termos e condições», `/Documents/Index/7`, linked from `/`, read 2026-12-22): nothing names robots or
automated access; clause 6 forbids copying the site without leave. `no-clause`, read as Kalibrr's case
(`shared/reading-terms.md`): copying restricts storing and publishing, not reading. The record carries the act's
title, bulletin, date, entity and the list's own one-line summary, and sends the reader to the act; no act text.

THE LIST: «152 resultados» on 2026-12-22, 15 a page, newest first (the newest of 2026-10-20). Each row: the act
(`/Bulletins/View?id=<n>`), its title with its bulletin, series and date, its entity, a one-line summary. The witness is
the stated «N resultados», met when the distinct acts read equal it. An act more than 60 days old is emitted and
counted as likely stale (a competition's deadline runs from its publication). A notice whose summary says «interno»
is open only to serving staff: it is emitted with `internal: true` and counted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime as dt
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "boe.incv.cv"
BASE = f"https://{HOST}"
# What the form sends, field for field, with only the act type and the part chosen (Q88). Two act types, each its own
# request and its own count (the pilote, 2026-12-22): «Anúncio de Concurso» and «Anúncio de concurso urgente».
TYPES = ((45, "Anúncio de Concurso", False), (38, "Anúncio de concurso urgente", True))
FORM_URL = (f"{BASE}/Bulletins?Query=&Series=&BOType=&Number=&Supplement=&Entity=&Part=9&IdxType={{t}}&Year="
            "&StartDate=&EndDate=&Highlight=false")
FORMS = {FORM_URL.format(t=t) for t, _, _ in TYPES}
PAGER_Q = re.compile(r"part=9&idxType=(?:45|38)&highlight=False&page=(?:[2-9]|[1-9]\d+)&rows=15")
PAGE_RE = r'href="/Bulletins\?part=9&amp;idxType={t}&amp;highlight=False&amp;page=(\d+)&amp;rows=15"'
NONE_RE = re.compile(r"Não existem\s+Boletins Oficiais\s+que correspondam aos critérios de pesquisa")
STATED_RE = re.compile(r"(\d[\d.]*)\s*resultados")   # a digit first: «Filtrar resultados» is a heading, not a count
CARD_RE = re.compile(r'(?s)<div class="card mb-2">\s*<div class="card-body">(.*?)</div>\s*</div>\s*</div>')
TITLE_RE = re.compile(r"^(.*?)\s+-\s+(Boletim Oficial n\.º.*?)\s+de\s+(\d{2})-(\d{2})-(\d{4})$")
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
STALE_DAYS = 60
MAX_PAGES = 40
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACES = {}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[gazette-cv] {msg}", file=sys.stderr)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def page_url(t, n):
    return FORM_URL.format(t=t) if n == 1 else f"{BASE}/Bulletins?part=9&idxType={t}&highlight=False&page={n}&rows=15"


def request(url):
    parts = urllib.parse.urlsplit(url)
    if url not in FORMS and not (parts.scheme == "https" and parts.netloc == HOST and parts.path == "/Bulletins"
                                and not parts.fragment and PAGER_Q.fullmatch(parts.query)):
        die(f"{url}: only the form's own address and its pager are read — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no crawl delay written; 2 s is ours
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def record(block, urgent=False):
    """The row's record, or None when it gives no act id or no title with its date."""
    link = re.search(r'<a href="/Bulletins/View\?id=(\d+)">(.*?)</a>', block, re.S)
    if not link:
        return None
    m = TITLE_RE.match(text(link.group(2)))
    if not m:
        return None
    ent = re.search(r'<div class="col-sm-12 fw-light small[^"]*">(.*?)</div>', block, re.S)
    summ = text(block[ent.end():]) if ent else ""
    return {"source": "gazette-cv", "country": "CV", "ledger_id": f"gazette-cv:{link.group(1)}", "id": link.group(1),
            "url": f"{BASE}/Bulletins/View?id={link.group(1)}", "title": m.group(1), "bulletin": m.group(2),
            "posted": f"{m.group(5)}-{m.group(4)}-{m.group(3)}",
            "entity": (text(ent.group(1)) or None) if ent else None, "summary": summ or None,
            "internal": bool(re.search(r"\binterno\b", summ, re.I)), "urgent": urgent}


def walk(t, label, urgent, on, seen, a, tally):
    """One act type's own list, from the form's address through its pager. Returns (stated, read, partial)."""
    linked, done, failed, stated, mine, bad, stale, internal = {1}, set(), [], None, 0, 0, 0, 0
    page_re = re.compile(PAGE_RE.format(t=t))
    while linked - done and len(done) < MAX_PAGES:
        n = min(linked - done)
        done.add(n)
        url = page_url(t, n)
        code, page = request(url)
        if code != 200:
            if n == 1:
                die(f"{url}: HTTP {code}", EXIT_PARTIAL)
            failed.append(f"page {n} ({code})")
            continue
        m = STATED_RE.search(page)
        if m and stated is None:
            digits = re.sub(r"\D", "", m.group(1))
            stated = int(digits) if digits else None
        linked |= {int(x) for x in page_re.findall(page)}
        blocks = CARD_RE.findall(page)
        if not blocks:
            if n == 1 and NONE_RE.search(text(page)):   # the site writes «<b>Boletins Oficiais</b>»
                stated = 0                       # the site's own sentence: no act of this type, a stated zero
                break
            if n == 1:
                die(f"{url}: HTTP 200, no result row and no «Não existem» — the page changed shape; INDETERMINATE, "
                    "not a zero.", EXIT_PARTIAL)
            failed.append(f"page {n} (no row)")
            continue
        for block in blocks:
            r = record(block, urgent)
            if r is None:
                bad += 1
                continue
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            mine += 1
            if (on - dt.date.fromisoformat(r["posted"])).days > STALE_DAYS:
                stale += 1                       # emitted all the same, and said: the rule for weak boards
            if r["internal"]:
                internal += 1
            if a.limit and tally["emitted"] >= a.limit:
                continue
            print(json.dumps(r, ensure_ascii=False))
            tally["emitted"] += 1
    left = sorted(linked - done)
    total = mine + bad
    note(f"{label}: «{stated if stated is not None else '?'} resultados» stated; {mine} distinct acts over {len(done)} "
         f"page(s), {stale} published more than {STALE_DAYS} days ago (likely closed), {internal} internal (serving "
         f"staff only), {bad} row(s) that do not read")
    if failed:
        note(f"{label}: pages that did not read: " + "; ".join(failed))
    if left:
        note(f"{label}: stopped at {MAX_PAGES} pages; linked and not read: {left[:5]}")
    if stated is None:
        note(f"{label}: the list stated no count: this type cannot be said whole")
    elif total != stated:
        note(f"{label}: read {total} against {stated} stated: this type is not whole")
    return bool(failed or left or bad or stated is None or total != stated)


def cmd_list(a):
    on, seen, tally, partial = today(), set(), {"emitted": 0}, False
    for t, label, urgent in TYPES:
        partial |= walk(t, label, urgent, on, seen, a, tally)
    note(f"{tally['emitted']} emitted over {len(TYPES)} act types")
    if partial:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Boletim Oficial de Cabo Verde — «Anúncio de Concurso», Part I1, every "
                                            "page. Issue #2707.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every competition notice the filter gives; the stale and internal ones said")
    s.add_argument("--limit", type=int, help="emit at most N records")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
