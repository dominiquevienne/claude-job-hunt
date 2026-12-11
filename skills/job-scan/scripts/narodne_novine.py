#!/usr/bin/env python3
"""Narodne novine (`narodne-novine.nn.hr`, Croatia): the vacancies of the official gazette, «Natječaji za radna
mjesta», read in the PDF of each advertisement issue.

  narodne_novine.py list [--issues 6] [--word ravnatelj]
  narodne_novine.py list --issue 2026/142

THE RULES (#2250): `robots.txt` refuses the site's search of adverts (`kategorija=3`) and one old issue. The home
page and the PDF of the issues are open. Every URL is guarded with `agents=("claude-user",)`.

THE SAME FILE CARRIES COURT NOTICES THAT NAME PRIVATE PEOPLE. Only the section of vacancies is cut into notices. **If
the heading that ends it is not recognised, the whole issue is left out and the run says so.** Nothing is ever
written to disk, and no sentence of a notice leaves beyond its subject and the body that issues it.

THE NOTICES are prose in three columns. Each ends with its number, «(8674)». What is read in it:
  issued_by   the words before «raspisuje» or «objavljuje»; they often start with an office («ravnateljica …»)
  title       the subject, from «za …» to the end of its sentence
  kind        `competition`, or `state-portal`: a short notice that the full text is on selekcija.gov.hr, which has a
              card of its own, so never add the two
  closes      worked out when the notice gives a number of days from its publication; null when it does not say so
              in those words. Null is not «open»: the reader must open the notice
Cancellations, corrections and calls reserved to people already in the civil service are counted, never emitted.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import datetime
import json
import re
import sys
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
import employmentgovsc as _pdf   # the ToUnicode PDF reader, reused rather than written twice

HOST = "narodne-novine.nn.hr"
BASE = f"https://{HOST}"
MAX_ISSUES = 10
STALE_DAYS = 30                 # an issue older than this is not read: the notices give 8 to 30 days

ISSUE = re.compile(r"/eli/oglasni/(\d{4})/(\d{1,3})/pdf")
START = "NATJEČAJI ZA RADNA MJESTA"
ENDS = {"OBAVIJESTI", "SUDSKI OGLASI"}
NUMBER = re.compile(r"\((\d{1,5})\)$")
MONTHS = {m: i for i, m in enumerate(("siječnja", "veljače", "ožujka", "travnja", "svibnja", "lipnja", "srpnja", "kolovoza", "rujna",
                                      "listopada", "studenoga", "prosinca"), 1)}
DATE = r"(\d{1,2})\. (" + "|".join(MONTHS) + r") (\d{4})"
WORDS = {"osam": 8, "deset": 10, "petnaest": 15, "dvadeset": 20, "trideset": 30}

VERB = re.compile(r"\b(?:raspisuj[eu]|objavljuj[eu](?: se)?|donosi|donio je|donijel[ao](?: je)?|oglašava)\b")
HEAD = re.compile(r"\b(?:OBAVIJEST|(?:PONOVLJENI )?(?:JAVNI )?NATJEČAJ|(?:JAVNI |INTERNI )?OGLAS|ISPRAVAK|PONIŠTENJE|ODLUK[AU]|IZMJEN[AEU]|DOPUN[AEU])\b")
CANCELLED = re.compile(r"PONIŠT|OBUSTAV")
CORRECTED = re.compile(r"ISPRAV|IZMJEN|DOPUN")
DAYS = re.compile(r"\b(\d{1,2}|" + "|".join(WORDS) + r")(?: \([^)]{1,20}\))? dana,? od (?:dana )?(?:njihove )?(?:objav|objavljivanja)")
BARE = re.compile(r"\b(?:OBAVIJEST O OBJAVI|(?:PONOVLJENI )?(?:JAVNI )?NATJEČAJ) (?=za |NATJEČAJA za )")
# After an office («ravnateljica …»), a body starts with one of these; anything else may be a person's name.
OFFICE = re.compile(r"\b(?:ravnatelj(?:ica)?|(?:pročelni|predsjedni|načelni|gradonačelni)(?:k|ca)|(?:dekan|župan|direktor|rektor)(?:ica)?)\b\s*", re.I)
BODY = re.compile(r"(?:Jedinstven|Upravn|Gradsk|Ured|Središnj|Općin|Grad|Dom|Dječj|Osnovn|Srednj|Škol|Zavod|Opć|Bolnic|Klini|Specijaln|Muzej|Javn|Hrvatsk|"
                  r"Državn|Županij|Agencij|Fakultet|Sveučiliš|Veleučiliš|Turističk|Ministarstv|Ljekarn|Centar|Centr|Knjižnic|Institut|Nacionaln|Općinsk|Visok|"
                  r"Vrhovn|Trgovačk|Gimnazij|Tehničk|Umjetničk|Učeničk|Pučk|Narodn|Studentsk|Poliklinik|Psihijatrijsk)\w*\b")
PERSON = re.compile(r"\b(?:dipl|mag|prof|dr|mr|spec|univ|bacc|oec|iur|ing)\.|\bkoj[ai] po ovlasti\b|\bv\. ?d\.", re.I)
PORTAL = re.compile(r"selekcija\.gov\.hr")

MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = _withheld.phone(r"(?:(?:\+|00)\s?385|0)[\s()/.-]*\d(?:[\s()/.-]?\d){6,9}", seven=True)

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop), beside what `declare` says left them.
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "issued_by", "kind", "issue", "page", "posted", "closes")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[narodne_novine] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=5.0)


def fetch(url):
    """(code, bytes, headers). No refusal is retried."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "hr,en;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=120) as r:
            return r.getcode(), r.read(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, b"", {}
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, b"", {}


def pages_of(raw):
    """The PDF → [[line] per page], the three columns put back one after the other."""
    objs = _pdf._objects(raw)
    cmaps = {}
    for num, body in objs.items():
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", body)
        d = _pdf._stream(objs.get(int(tu.group(1)), b"")) if tu else None
        if d:
            cmaps[num] = _pdf._cmap(d)
    metrics, pages = _pdf._metrics(objs), []
    for _num, contents, fonts in _pdf._page_objects(objs):
        data = b"\n".join(d for d in (_pdf._stream(objs.get(c, b"")) for c in contents) if d)
        pages.append(columns(_pdf._runs(data, cmaps, fonts, metrics)))
    return pages


def columns(runs, width=172.7, banner=712):
    """[(y, x, text, size, width)] of one page → its lines in reading order.

    The margin moves from a left page to a right page, so it is measured: the leftmost place where a dozen lines
    start. The page's banner comes first, as a line of its own.
    """
    starts = collections.Counter(round(r[1]) for r in runs if r[0] < banner)
    often = [x for x, n in starts.items() if n >= 12] or list(starts)
    left, rows = min(often, default=0), {}
    for y, x, t, _size, w in runs:
        col = -1 if y >= banner else min(2, max(0, int((x - left + 6) // width)))
        rows.setdefault((col, -y), []).append((x, t, w))
    out = []
    for key in sorted(rows):
        line, pen = "", None
        for x, t, w in sorted(rows[key]):
            if pen is not None and x - pen > 1.4 and not line.endswith(" ") and not t.startswith(" "):
                line += " "
            line, pen = line + t, x + w
        line = " ".join(line.split())
        if line:
            out.append(line)
    return out


def join(lines):
    """Lines → one text, the words cut at the end of a line put back together."""
    return re.sub(r"\s+", " ", re.sub(r"(?<=\w) ?-\s(?=[a-zčćžšđ])|(?<=[A-ZČĆŽŠĐ]{2}) ?-\s(?=[A-ZČĆŽŠĐ]{2})", "", " ".join(lines))).strip()


def day(s):
    m = re.search(DATE, (s or "").lower())
    try:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1))) if m else None
    except ValueError:
        return None


def section(pages):
    """(the notices of the vacancies [(number, page, text)], a reason when there is none to give)."""
    lines = [(n, l) for n, p in enumerate(pages, 1) for l in p if not re.search(r"BROJ \d+ – STRANICA|STRANICA \d+ – BROJ", l)]
    at = next((k for k in range(len(lines) - 1) if join([lines[k][1], lines[k + 1][1]]) == START), None)
    if at is None:
        return [], "none" if any(l in ENDS for _n, l in lines) else "unrecognised"
    end = next((k for k in range(at + 2, len(lines)) if lines[k][1] in ENDS), None)
    if end is None:
        return [], "open-ended"
    out, cur = [], []
    for n, l in lines[at + 2:end]:
        cur.append((n, l))
        m = NUMBER.search(l)
        if m:
            body = join(x for _n, x in cur)
            if out or len(body) > 150 or VERB.search(body):                     # the end of the notice before, printed under the heading, is not one
                out.append((m.group(1), cur[0][0], body))
            cur = []
    return out, None


def clip(s, most=200):
    s = " ".join(s.split()).strip(" ,;:–-")
    s = PHONE.sub("[telephone withheld]", MAIL.sub("[e-mail withheld]", s))
    return s if len(s) <= most else s[:most].rsplit(" ", 1)[0] + "…"


def issuer(s):
    """The words before the verb → the body that issues the notice, or None. **Never a person's name**: an office is
    often followed by one («v. d. ravnateljica Ana Horvat, dipl. …»), so what does not look like a body is dropped."""
    s = re.split(r"\)\s*,?|;|\bgodine,?\s", s)[-1]
    s = re.split(r",?\s(?:na temelju|na osnovi|sukladno|OIB)\b", s)[0].strip(" ,")
    if PERSON.search(s):
        return None
    if re.match(r"(?:Na temelju|Sukladno|Pravilnik|i |te )", s):
        return None
    m = OFFICE.match(s)
    if m:
        s = s[m.end():]
        if not BODY.match(s):
            return None
    elif not (BODY.search(s) or re.search(r"\b[a-zčćžšđ]{4,}", s)) or OFFICE.search(s):
        return None                     # two capitalised words alone, or a name followed by its office
    return clip(s) if len(s) > 3 and s[:1].isupper() else None


def read(text, posted):
    """One notice → {kind, issued_by, title, closes}, or None when its words are not recognised."""
    v = next((m for m in VERB.finditer(text) if HEAD.match(text[m.end():].lstrip(" :"))), None)
    bare = None if v else BARE.search(text)
    if not v and not bare:
        return None
    rest = text[v.end():].lstrip(" :") if v else text[bare.start():]
    head = re.match(r"(?:[A-ZČĆŽŠĐ0-9/.,–-]+ ?)+(?= |$)", rest)
    head = head.group(0) if head else ""
    if re.match(r"ODLUK[AU] kojom se poništava", rest):
        return {"kind": "cancelled"}
    if CANCELLED.search(head) or CORRECTED.search(head):
        return {"kind": "cancelled" if CANCELLED.search(head) else "corrected"}
    if re.search(r"INTERN", head) and "NATJEČAJ" not in head:
        return {"kind": "internal"}
    portal = head.startswith("OBAVIJEST") and bool(PORTAL.search(rest.replace(" ", "")))
    subject = re.search(r"\bza\b.*", rest[max(0, rest.lower().find("objavljen", max(0, rest.find("gov.hr")))):] if portal else rest[len(head):])
    if not subject:
        return None
    sub = subject.group(0)
    for m in re.finditer(r"(?<=[a-zčćžšđ)])([.:;])(?= |$)", sub):
        if m.group(1) != ":" or m.start() > 140:           # «na radno mjesto: – referent»: the post comes after the colon
            sub = sub[:m.start()]
            break
    sub = re.split(r"\s(?:Uvjeti|Opis poslova|Potrebno stručno|Posebni uvjeti|Opći uvjeti|Mjesto rada)\b", sub)[0]
    m = DAYS.search(rest)
    start = (day(rest) if portal else None) or posted
    n = (int(m.group(1)) if m.group(1).isdigit() else WORDS[m.group(1)]) if m else None
    return {"kind": "state-portal" if portal else "competition", "issued_by": issuer(text[:v.start()]) if v else None, "title": clip(sub),
            "closes": (start + datetime.timedelta(days=n)).isoformat() if n and start else None}


def cmd_list(a, get=None, today=None, pages=pages_of):
    get, today = get or fetch, today or datetime.date.today()
    if a.issue:
        m = re.fullmatch(r"(\d{4})/(\d{1,3})", a.issue)
        if not m:
            die("--issue is written YEAR/NUMBER, as 2026/142.")
        issues = [(int(m.group(1)), int(m.group(2)))]
    else:
        if not 1 <= a.issues <= MAX_ISSUES:
            die(f"--issues goes from 1 to {MAX_ISSUES}.")
        code, body, headers = get(BASE + "/")
        home = decode_body(body, headers)[0] if code == 200 else ""
        issues = sorted({(int(y), int(n)) for y, n in ISSUE.findall(home)}, reverse=True)[:a.issues]
        if not issues:
            die(f"{BASE}/: HTTP {code}, no advertisement issue linked — "
                f"{'the page changed; a misreading, not an empty gazette' if code == 200 else 'it was not read'}.", EXIT_PARTIAL)
    c, seen, bad, empty, done = collections.Counter(), set(), [], [], []
    for y, n in issues:
        url = f"{BASE}/eli/oglasni/{y}/{n}/pdf"
        code, raw, _h = get(url)
        if code != 200 or not raw.startswith(b"%PDF"):
            bad.append(f"{y}/{n} (HTTP {code}, {'not a PDF' if code == 200 else 'not read'})")
            continue
        got = pages(raw)
        posted = next((day(l) for p in got for l in p if re.search(r"STRANICA \d+", l) and day(l)), None)
        if not posted:
            bad.append(f"{y}/{n} (no date on its pages)")
            continue
        if not a.issue and (today - posted).days > STALE_DAYS:
            continue
        notices, why = section(got)
        if why == "none":
            empty.append(f"{y}/{n}")
            continue
        if why:
            bad.append(f"{y}/{n} ({'the end of the vacancies was not recognised, so nothing of it is given' if why == 'open-ended' else 'no section recognised'})")
            continue
        done.append(f"{y}/{n}")
        for num, page, body in notices:
            c["read"] += 1
            if (y, num) in seen:
                c["repeat"] += 1
                continue
            seen.add((y, num))
            r = read(body, posted)
            if not r or r["kind"] in ("cancelled", "corrected", "internal"):
                c[r["kind"] if r else "unreadable"] += 1
                continue
            if r["closes"] and r["closes"] < today.isoformat():
                c["closed"] += 1
                continue
            if a.word and a.word.lower() not in f"{r['title']} {r['issued_by'] or ''}".lower():
                c["other"] += 1
                continue
            rec = {"source": "narodne_novine", "country": "HR", "ledger_id": f"narodne_novine:{y}-{num}", "id": f"{y}-{num}",
                   "url": f"{url}#page={page}", "issue": f"{y}/{n}", "page": page, "posted": posted.isoformat(), **r}
            print(json.dumps(declare({k: rec.get(k) for k in KEEP}), ensure_ascii=False), flush=True)
            c["emitted"] += 1
            c["portal"] += r["kind"] == "state-portal"
            c["undated"] += not r["closes"]
    note(f"**{c['emitted']} emitted** of {c['read']} notices read in issue(s) {', '.join(done) or 'none'}. Of them {c['portal']} only point to the State "
         f"portal (never add them to its own count) and {c['undated']} give no closing day in words that could be read: open those first. Set aside: "
         f"{c['closed']} past their last day, {c['internal']} open to civil servants only, {c['cancelled']} cancellation(s), {c['corrected']} correction(s), "
         f"{c['other']} without the word asked, {c['repeat']} repeat(s). {c['unreadable']} notice(s) unreadable. "
         f"{'Without vacancies: ' + ', '.join(empty) + '. ' if empty else ''}{'UNREAD: ' + '; '.join(bad) + '.' if bad else 'No issue unread.'} "
         f"One notice can open several posts. The gazette states no total.")
    if bad or c["unreadable"]:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Narodne novine (Croatia): the vacancies of the official gazette.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancies of the latest issues, each one a PDF")
    s_.add_argument("--issues", type=int, default=6, help=f"how many of the latest issues (6, about two weeks; {MAX_ISSUES} at most)")
    s_.add_argument("--issue", help="one issue only, as 2026/142")
    s_.add_argument("--word", help="a word of the subject or of the issuing body, in Croatian")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
