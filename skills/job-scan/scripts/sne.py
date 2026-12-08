#!/usr/bin/env python3
"""Sistema Nacional de Empleo (`www.sistemanacionalempleo.es`, Spain) — «ofertas en difusión», per autonomous community.

  sne.py regions
  sne.py jobs [--region NN ...] [--limit N]
  sne.py ad   --id <12 digits>

ONE NATIONAL HOST FOR THE REGIONAL SERVICES' OFFERS

Spain splits public employment among seventeen regional services. Their offers
put into national diffusion are listed by the SEPE's Sistema Nacional de
Empleo: `/SNE_ListadoOfertasDifusionWEB/consultarOfertas.do` names one link per
community (19 on 2026-12-07, codes 01–19), and each link answers a PDF headed
«Ofertas en difusión a fecha dd/mm/yyyy», page after page «Página n de m».
INAEM (Aragón) publishes its offers ONLY there (#1016, #1650).

`regions` reads the list from the page each run; nothing is hard-coded.

THE PDF IS READ IN MEMORY, WITH THE STANDARD LIBRARY

FOP 0.20.5 writes each content stream ASCII85 then Flate, in two standard
Type 1 fonts (Helvetica, Helvetica-Bold, WinAnsi), one `1 0 0 1 x y Tm [...] TJ`
per line, a kerning of -278 for a space. The left column (x < 240) carries the
fields: the title in bold, the locality in bold with «( PROVINCE )», «Oferta:»
and its 12-digit identifier (the community's code first), a date, «Oficina:»
and the public employment office. The right column carries the free text,
which may run onto the next page. A bold «Sector Profesional: …» line heads
each sector.

`url` is the offer's own public page,
`/OfertaDifusionWEB/detalleOferta.do?modo=inicio&id=<id>` — 200 without a session
on 2026-12-07, and it states «Fecha de inicio» (the PDF's date) and «Fecha de
fin», which the PDF does not; `ad --id` reads it.

WHAT A RUN CHECKS

Each PDF states its page count; a PDF whose pages read differ from «de m» is a
failed reading. The date «a fecha …» is carried per record as `listed_on`, the
freshness witness. **The host states no count of offers**, so the counts are
ours, by identifier.

WHAT IS NEVER CARRIED

The free text holds recruiters' addresses and numbers (Aragón, 2026-12-07: 310
e-mail addresses, 330 nine-digit runs). It is carried with each replaced by a
marker, declared in `withheld_fields`. The office is a public employment
office, not a recruiter, and is carried.

The host's `robots.txt` declares a sitemap and NO group: nothing is closed
(`certain: True`). No `Crawl-delay`; 2 s are ours.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import base64
import collections
import html as html_mod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib

from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.sistemanacionalempleo.es"
BASE = "https://" + HOST
REGIONS = BASE + "/SNE_ListadoOfertasDifusionWEB/consultarOfertas.do?frame=NO&anularCompFlujo=true"
DETAIL = BASE + "/OfertaDifusionWEB/detalleOferta.do?modo=inicio&id={}"
REGION_LINK = re.compile(
    r'<a[^>]*href="(consultarOfertasFrm\.do\?[^"]*?modo=verPDF[^"]*?filtroCA=(\d{2})[^"]*)"[^>]*>\s*([^<]+?)\s*<')
OFFER_ID = re.compile(r"^\d{12}$")
DAY = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
AS_OF = re.compile(r"Ofertas en difusi\S+n a fecha (\d{2}/\d{2}/\d{4})")
PAGE_OF = re.compile(r"P\S+gina\s+(\d+)\s+de\s+(\d+)")
RIGHT_COLUMN = 240.0

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<![\d/])\+?\(?\d[\d\s().\-/]{6,}\d(?!\d)")
DIGITS_FOR_A_PHONE = 9

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8


# #1650: what a `jobs` run must produce to count as working — measured LIVE on 2026-12-07
# (see the card): title, url, ledger_id filled on every offer the sweep emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[sne] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours, and declared as ours.
_PACE = Pace(HOST, own=2.0)


def fetch(url, binary=False):
    """(code, bytes when binary else text)."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA,
        "Accept": "application/pdf,*/*;q=0.8" if binary else "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    })
    try:
        with _gated.urlopen(req, timeout=180) as r:
            raw = r.read()
            return r.getcode(), raw if binary else decode_body(raw, r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, b"" if binary else ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


# ------------------------------------------------------------------ the PDF --

_OBJ = re.compile(rb"(\d+)\s+\d+\s+obj\b(.*?)\bendobj", re.S)
_STREAM = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)
_OP = re.compile(rb"/(F\d+)\s+([\d.]+)\s+Tf"
                 rb"|1 0 0 1 (-?[\d.]+) (-?[\d.]+) Tm"
                 rb"|\[((?:\\.|[^\]\\])*)\]\s*TJ"
                 rb"|(\((?:\\.|[^\\)])*\))\s*Tj")
_TOKEN = re.compile(rb"\((?:\\.|[^\\)])*\)|-?\d+(?:\.\d+)?")
_ESC = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}


def _decode_stream(body):
    m = _STREAM.search(body or b"")
    if not m:
        return b""
    data, head = m.group(1), body.split(b"stream", 1)[0]
    if b"ASCII85Decode" in head:
        data = data.strip()
        if data.endswith(b"~>"):
            data = data[:-2]
        data = base64.a85decode(data)
    if b"FlateDecode" in head:
        data = zlib.decompress(data)
    return data


def _unescape(s):
    out, i = bytearray(), 0
    while i < len(s):
        c = s[i]
        if c == 0x5C and i + 1 < len(s):
            n = s[i + 1]
            if 0x30 <= n <= 0x37:
                k = i + 1
                while k < len(s) and k < i + 4 and 0x30 <= s[k] <= 0x37:
                    k += 1
                out.append(int(s[i + 1:k], 8) & 0xFF)
                i = k
                continue
            out.append(_ESC.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return out.decode("cp1252", "replace")


def pdf_pages(raw):
    """The document → the content of each page, in object order (FOP writes pages in order)."""
    objs = {int(m.group(1)): m.group(2) for m in _OBJ.finditer(raw)}
    pages = []
    for num in sorted(objs):
        body = objs[num]
        if re.search(rb"/Type\s*/Page\b", body):
            c = re.search(rb"/Contents\s+(\d+)\s+0\s+R", body)
            pages.append(_decode_stream(objs.get(int(c.group(1)), b"")) if c else b"")
    return pages


def runs(content):
    """[(x, y, font, text)] in drawing order; a kerning of -200 or less is a space."""
    font, x, y, out = None, None, None, []
    for m in _OP.finditer(content):
        if m.group(1):
            font = m.group(1).decode()
        elif m.group(3):
            x, y = float(m.group(3)), float(m.group(4))
        else:
            arr = m.group(5) if m.group(5) is not None else m.group(6)
            t = ""
            for tok in _TOKEN.findall(arr):
                if tok.startswith(b"("):
                    t += _unescape(tok[1:-1])
                elif float(tok) <= -200:
                    t += " "
            if x is not None:
                out.append((x, y, font, t))
    return out


# ------------------------------------------------------------------ offers --

def _is_a_dated_span(g):
    parts = re.split(r"\s*[-–—]\s*", g.strip())
    return len(parts) == 2 and all(is_date(x) for x in parts)


def _phone(m):
    g = m.group(0)
    if sum(c.isdigit() for c in g) < DIGITS_FOR_A_PHONE or is_date(g) or _is_a_dated_span(g):
        return g
    return "[telephone withheld]"


def scrub(s):
    """The text with its e-mail addresses and telephone numbers withheld."""
    return PHONE_RE.sub(_phone, MAIL_RE.sub("[e-mail withheld]", s))


def plain(s):
    """The free text as a reader sees it: the literal tags the PDF prints are dropped."""
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"</?[A-Za-z][^<>]{0,40}>", " ", s))).strip()


def iso(day):
    m = DAY.match((day or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def offers_of(pages):
    """(offers, as_of, stated_pages, footers_read) from the decoded pages of one PDF.

    An offer is a block of the left column from its bold title to its «Oficina:» line;
    the right column's lines belong to the block whose top is at or above them. A block
    may straddle a page break (29 of 576 in Aragón's PDF, 2026-12-07, before this was
    read across pages), so the block being read and its state carry over, and the right
    column above a page's first block continues it."""
    offers, as_of, stated, footers = [], None, None, 0
    # an offer may straddle a page break: the block being read, and where it is, persist
    sector, cur, state = None, None, "idle"
    for content in pages:
        carried = cur
        rs = runs(content)
        body = []
        for x, y, f, t in rs:
            m = AS_OF.search(t)
            if m:
                as_of = as_of or m.group(1)
                p = PAGE_OF.search(t)
                if p:
                    footers += 1
                    stated = int(p.group(2))
                continue
            if t.startswith("OFERTAS DE EMPLEO EN DIFUSI"):
                continue
            body.append((x, y, f, t))
        left = sorted(((x, y, f, t) for x, y, f, t in body if x < RIGHT_COLUMN), key=lambda r: (-r[1], r[0]))
        right = [(y, t) for x, y, f, t in body if x >= RIGHT_COLUMN]
        blocks = []
        for x, y, f, t in left:
            if f == "F3" and t.startswith("Sector Profesional:"):
                sector = t.split(":", 1)[1].strip() or None
                state = "idle"
                continue
            if state in ("idle", "office") and f == "F3" and not t.startswith("Oferta:"):
                cur = {"top": y, "title": [(y, t)], "place": None, "province": None, "id": None,
                       "dated": None, "office": None, "sector": sector, "text": []}
                blocks.append(cur)
                state = "title"
                continue
            if cur is None:
                continue
            if state == "title" and f == "F3" and not t.startswith("Oferta:"):
                cur["title"].append((y, t))
                continue
            if state == "province" and f == "F1":
                # «( » closed on the next line: «SEGOVIA )» (20 offers of 1 451, 2026-12-07)
                cur["province"] = ((cur["province"] or "") + " " + t.strip().rstrip(")")).strip() or None
                state = "place" if t.strip().endswith(")") else "province"
                continue
            if state == "title" and f == "F1" and t.strip().startswith("("):
                # the locality is the bold line on the SAME baseline as «( PROVINCE )»
                same = [e for e in cur["title"] if abs(e[0] - y) < 1.0]
                if same:
                    cur["place"] = same[0][1].strip() or None
                    cur["title"].remove(same[0])
                cur["province"] = t.strip().strip("()").strip() or None
                state = "place" if t.strip().endswith(")") else "province"
                continue
            if f == "F3" and t.startswith("Oferta:"):
                state = "id"
                continue
            if state == "id" and f == "F1" and OFFER_ID.match(t.strip()):
                cur["id"] = t.strip()
                state = "date"
                continue
            if state == "date" and f == "F1" and DAY.match(t.strip()):
                cur["dated"] = iso(t)
                state = "office?"
                continue
            if f == "F1" and t.startswith("Oficina:"):
                cur["office"] = t.split(":", 1)[1].strip() or None
                state = "office"
                continue
            if state == "office" and f == "F1":
                cur["office"] = ((cur["office"] or "") + " " + t.strip()).strip()
        for y, t in sorted(right, key=lambda r: -r[0]):
            owner = carried                 # above the page's first block: the offer carried over
            for b in blocks:
                if b["top"] + 2 >= y:
                    owner = b
            if owner is not None:
                owner["text"].append(t)
        offers.extend(blocks)
    return offers, as_of, stated, footers


def record(b, region, region_name, as_of):
    oid = b["id"]
    rec = {
        "source": "sne", "country": "ES",
        "ledger_id": f"sne:{oid}", "id": oid,
        "url": DETAIL.format(oid),
        "region_code": region, "region": region_name,
        "title": " ".join(t for _, t in b["title"]).strip() or None,
        "location": b["place"], "province": b["province"],
        "sector": b["sector"], "office": b["office"],
        "dated": b["dated"], "listed_on": iso(as_of),
        "details": scrub(plain(" ".join(b["text"]))) or None,
    }
    held = taken(rec)
    if held:
        rec["withheld_fields"] = held
        if withheld_a_contact(held):
            rec["contacts_withheld"] = True
    return rec


def regions():
    code, page = fetch(REGIONS)
    if code != 200:
        die(f"{REGIONS}: HTTP {code}.")
    out = [(c, html_mod.unescape(name).strip(), urllib.parse.urljoin(REGIONS, html_mod.unescape(href)))
           for href, c, name in REGION_LINK.findall(page)]
    if not out:
        die(f"{REGIONS}: {len(page)} characters and no community link — the page changed; "
            f"a misreading, not an empty list.", EXIT_PARTIAL)
    return out


def cmd_regions(a):
    for c, name, url in regions():
        print(json.dumps({"region_code": c, "region": name, "url": url}, ensure_ascii=False))


def cmd_jobs(a):
    rows = regions()
    if a.region:
        want = set(a.region)
        unknown = want - {c for c, _, _ in rows}
        if unknown:
            die(f"no community with code {', '.join(sorted(unknown))} in the host's list", EXIT_GONE)
        rows = [r for r in rows if r[0] in want]
    seen, emitted, failed, per = set(), 0, [], []
    for code_ca, name, url in rows:
        code, raw = fetch(url, binary=True)
        if code != 200 or not raw.startswith(b"%PDF"):
            failed.append((code_ca, f"HTTP {code}" if code != 200 else "not a PDF"))
            continue
        try:
            pages = pdf_pages(raw)
            blocks, as_of, stated, footers = offers_of(pages)
        except (ValueError, zlib.error) as e:
            failed.append((code_ca, f"{type(e).__name__}: {e}"))
            continue
        noid = sum(1 for b in blocks if not b["id"])
        if stated is not None and stated != len(pages):
            failed.append((code_ca, f"{len(pages)} page(s) read, the PDF states {stated}"))
        n_here, distinct_here = 0, set()
        for b in blocks:
            if not b["id"]:
                continue
            distinct_here.add(b["id"])
            if b["id"] in seen:
                continue
            seen.add(b["id"])
            if a.limit and emitted >= a.limit:
                continue
            print(json.dumps(record(b, code_ca, name, as_of), ensure_ascii=False))
            emitted += 1
            n_here += 1
        per.append(f"{code_ca} {name}: {len(distinct_here)} ({len(pages)} p., a fecha {as_of})"
                   + (f", {noid} block(s) without an identifier" if noid else ""))
        if noid:
            failed.append((code_ca, f"{noid} block(s) without an identifier"))
    note(f"{len(rows)} community list(s) read; {len(seen)} distinct offer(s), {emitted} emitted. "
         + "; ".join(per)
         + (". FAILED: " + "; ".join(f"{c} ({w})" for c, w in failed) if failed else "")
         + ". **The host states no count of offers** — these are ours, by identifier.")
    if failed and not emitted:
        sys.exit(EXIT_BROKEN)
    if failed:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    oid = a.id.strip()
    if not OFFER_ID.match(oid):
        die(f"{oid}: not an offer identifier — expected 12 digits, the community's code first")
    url = DETAIL.format(oid)
    code, page = fetch(url)
    if code in (404, 410):
        die(f"{url}: HTTP {code}", EXIT_GONE)
    if code != 200 or oid not in page:
        die(f"{url}: HTTP {code}{'' if code != 200 else ', and the page does not name the offer'} — "
            f"a misreading here, not a closed offer.")
    text = re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", re.sub(
        r"(?s)<script.*?</script>|<style.*?</style>", "", page))))
    def after(label):
        m = re.search(re.escape(label) + r"\s*:?\s*(\d{2}/\d{2}/\d{4})", text)
        return iso(m.group(1)) if m else None
    rec = {"source": "sne", "country": "ES", "ledger_id": f"sne:{oid}", "id": oid, "url": url,
           "region_code": oid[:2], "starts": after("Fecha de inicio"), "ends": after("Fecha de fin")}
    # the page names «Descripción» more than once; the title is the one before «Datos Localidad»
    m = re.search(r"Descripci\S+n\s+([^:]{1,200}?)\s+Datos Localidad", text)
    rec["title"] = m.group(1).strip() if m else None
    print(json.dumps(rec, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description="Spanish public-employment offers in national diffusion, one PDF per autonomous community, "
                    "from the Sistema Nacional de Empleo.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("regions", help="the communities the host lists, with their codes")
    r.set_defaults(fn=cmd_regions)
    j = sub.add_parser("jobs", help="every offer of the communities' PDFs")
    j.add_argument("--region", action="append", help="a community code (01–19), repeatable; default all")
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    d = sub.add_parser("ad", help="one offer's public page, with its start and end dates")
    d.add_argument("--id", required=True)
    d.set_defaults(fn=cmd_ad)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
