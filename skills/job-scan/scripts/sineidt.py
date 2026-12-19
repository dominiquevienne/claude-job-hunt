#!/usr/bin/env python3
"""IDT/SINE Ceará — the public employment service of the State of Ceará (Instituto de
Desenvolvimento do Trabalho, Brazil): the state's list of available vacancies.

  sineidt.py jobs [--limit N]

THE LIST (#2486)

Found through the site's own navigation, never guessed. `idt.org.br`'s menu «Consulte vagas
disponíveis» leads to `vagas.idt.org.br`; gov.br's state-service page points to
`idt.org.br/vagas-disponiveis/4408`, which redirects there. The page loads the whole list from
one public GET named in its own `js/app.js`, `fetch("/api/vagas")`. No login, key or token is
involved. One run makes ONE request.

The answer is `{"vagas": [...], "total": N, "ultima_atualizacao": "dd/mm/yyyy",
"edicao_postagem": ..., "atualizado_em": ...}`. On 2026-12-19 at 12:07:34Z it held 837 vacancies,
`total: 837`, 2 098 posts in 30 municipalities, last updated 18/12/2026. **`total` counts
vacancies, not posts**, and the rows are checked against it: a difference makes the run partial.

WHAT IS OPEN

The list is the service's list of vacancies available now, republished every working day
(«edição» Manhã or Tarde). It carries no deadline. A row is emitted while the list's
`ultima_atualizacao` is no more than `STALE_DAYS` behind today **in Fortaleza (UTC−3)**, never the
machine's day. The record says `"open_by": "listed"` and `"list_date"`, and has no `closes`.
Past that, the run emits nothing and is partial: the service may have stopped publishing.

EACH VACANCY

The occupation and its CBO code, the employer, the municipality of work (`, CE`), the number of
posts, the PcD status (`regular`, `inclusiva` open to all and accessible, `exclusiva` reserved
for people with disabilities), the contract type, the education and experience asked, the
salary when the row gives one (most rows do not), the date it was posted and the SINE unit that
handles it. `url` is the site's own link for one vacancy, `mapa.html?vaga=<id>`.

**WHAT IS NEVER EMITTED.** Every row also carries the unit's staff: `responsavel_unidade` (a
person's name), `celular_responsavel` (a mobile number), `telefone_unidade`, `email_contato`,
the unit's street address and its coordinates. None of these are read into a record. The
fields that are emitted are scrubbed of e-mails and telephone numbers all the same, and a
scrub is declared.

The rules: `vagas.idt.org.br/robots.txt` answers 404 (no rules, for certain, 2026-12-19). No
`Crawl-delay`: 2 s are ours, and one request is all a run makes. Terms: the list's site links
none; `idt.org.br/politica-privacidade` holds no clause on use, copying or automation.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _withheld import taken, withheld_a_contact
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "vagas.idt.org.br"
BASE = f"https://{HOST}"
API = f"{BASE}/api/vagas"
STALE_DAYS = 7
# Fortaleza is UTC−3 all year: Brazil abolished daylight saving in 2019 (Decree 9.772).
BRT = datetime.timezone(datetime.timedelta(hours=-3))
OPEN_BY = "listed"
PCD = {"regular": None, "inclusiva": "open to all, accessible to people with disabilities",
       "exclusiva": "reserved for people with disabilities"}

PHONE_RE = _withheld.phone(r"\+?\(?\d[\d\s().-]{7,}\d")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WITHHELD_MARKERS = (("e-mail", "[e-mail withheld]"), ("telephone", "[telephone withheld]"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# What a `jobs` run must produce to count as working: title, url, ledger_id on every vacancy
# emitted. **SCOPE: every row of `/api/vagas`, the state's whole list, checked against its
# `total`, while the list is no more than a week old.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sineidt] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "application/json", "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def scrub(s):
    return PHONE_RE.sub("[telephone withheld]", MAIL_RE.sub("[e-mail withheld]", str(s or ""))).strip()


def declare(r):
    """Name what the markers in `r` say was withheld, and declare it when it reaches a person."""
    w = taken(r, WITHHELD_MARKERS)
    if withheld_a_contact(w):
        r["withheld_fields"] = w
        r["contacts_withheld"] = True
    return r


def iso(dmy):
    """'18/12/2026' → '2026-12-18', or None."""
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", str(dmy or ""))
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def record(v, list_date):
    """One row of `/api/vagas` → a record, or None when it has no id or no occupation.
    Only the fields named here are read: the staff's names, telephones, e-mails, the unit's
    address and coordinates never enter a record."""
    vid = str(v.get("id") or "").strip()
    occ = scrub(v.get("ocupacao"))
    if not re.fullmatch(r"\d+", vid) or not occ:
        return None
    place = scrub(v.get("municipio_trabalho") or v.get("municipio"))
    try:
        posts = int(v.get("qtde_vagas"))
    except (TypeError, ValueError):
        posts = None
    return declare({
        "source": "sineidt", "country": "BR",
        "ledger_id": f"sineidt:{vid}", "id": vid,
        "url": f"{BASE}/mapa.html?vaga={urllib.parse.quote(vid)}",
        "title": occ,
        "cbo": scrub(v.get("codigo_cbo")) or None,
        "employer": scrub(v.get("empresa")) or None,
        "location": f"{place}, CE" if place else None,
        "posts": posts,
        "pcd": PCD.get(str(v.get("pcd") or "").strip().lower(), scrub(v.get("pcd")) or None),
        "contract": scrub(v.get("tipo_contratacao")) or None,
        "education": scrub(v.get("escolaridade")) or None,
        "experience": scrub(v.get("experiencia")) or None,
        "salary": scrub(v.get("salario")) or None,
        "posted": iso(v.get("data")),
        "unit": scrub(v.get("unidade")) or None,
        "list_date": list_date,
        "open_by": OPEN_BY,
    })


def local_today(now=None):
    """Fortaleza's date, 'YYYY-MM-DD', for an aware `now` (default: this instant)."""
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(BRT).date().isoformat()


def cmd_jobs(a, get=fetch, today=None):
    today = today or local_today()
    code, body = get(API)
    if code != 200:
        die(f"{API}: HTTP {code}")
    try:
        data = json.loads(body)
    except ValueError:
        die(f"{API}: not JSON — the service changed; a misreading.", EXIT_PARTIAL)
    rows = data.get("vagas") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not rows:
        die(f"{API}: no `vagas` list, or an empty one — a whole state with no vacancy is a "
            f"misreading, not an empty list.", EXIT_PARTIAL)
    total = data.get("total")
    list_date = iso(data.get("ultima_atualizacao"))
    if list_date is None:
        die(f"{API}: no readable `ultima_atualizacao` — a misreading.", EXIT_PARTIAL)
    recs, seen, dup = [], set(), 0
    for v in rows:
        r = record(v, list_date) if isinstance(v, dict) else None
        if r is not None and r["id"] in seen:
            dup += 1
            continue
        if r is not None:
            seen.add(r["id"])
        recs.append(r)
    unreadable = sum(1 for r in recs if r is None)
    age = (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(list_date)).days
    stale = age > STALE_DAYS
    emitted = 0
    if not stale:
        for r in recs:
            if r is None or (a.limit and emitted >= a.limit):
                continue
            print(json.dumps(r, ensure_ascii=False))
            emitted += 1
    posts = sum(r["posts"] or 0 for r in recs if r)
    head = (f"{emitted} vacancy row(s) emitted" if not stale
            else f"0 emitted: the list was last updated {list_date}, {age} days before today ({today})")
    note(f"{head}. {API}: {len(rows)} row(s) against total {total}, {posts} post(s), list of {list_date}; "
         f"{unreadable} unreadable, {dup} duplicate id(s). No staff name, telephone or e-mail is emitted.")
    if total != len(rows) or unreadable or dup or stale:
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="IDT/SINE Ceará: the state's list of available vacancies.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="every vacancy of the state's list, while the list is under a week old")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
