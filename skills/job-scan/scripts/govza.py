#!/usr/bin/env python3
"""South African Government — «Government jobs this week» (`www.gov.za`, South Africa): the DPSA's weekly
Public Service Vacancy Circular, read from the two PDFs the page links. Issue #2600.

  govza.py jobs [--max-documents N]

THE PAGE: `/government-jobs-week` says the circular «is published on a weekly basis (except for December)».
It links the complete circular («Public Service Vacancy Circular No. 44 of 4 December 2026») and two parts,
«Download PDF of National Government jobs» and «… of Provincial Government jobs». The two parts ARE the
circular's annexures; the complete file repeats them, so it is not read. No address is composed: the
week's addresses come from the page.

THE DOCUMENT: each annexure opens with `ANNEXURE X`, then its department in capitals (a provincial one in
two lines: «PROVINCIAL ADMINISTRATION: <PROVINCE>» and «DEPARTMENT OF …»), then a `CLOSING DATE : …` that
binds its posts unless a post writes its own. Each post is `POST 44/NN : <TITLE> REF NO: <ref>` (the
reference sometimes on the next line), then `SALARY :`, `CENTRE :`, `REQUIREMENTS :`, `DUTIES :`,
`ENQUIRIES :`, `APPLICATIONS :`, `NOTE :`. The PDFs are read in memory by the shared reader of
`employmentgovsc.py` (#2600 taught it the lone CR and object streams) and never written to disk.

WHAT IS NEVER EMITTED: `ENQUIRIES` names an officer and a telephone number, `APPLICATIONS` a postal
address or an e-mail, and both stay in the document. A record names what it left in `withheld_fields`;
an e-mail or a number found in an emitted field is replaced and named too.

THE RECORD: post number, title, reference, department, province (none for a national department),
centre, salary as written, closing date as an ISO date, the circular's number and date, and the PDF it
came from. A post whose closing day has passed is set aside and counted. A post with no readable title
or closing date makes the run partial (exit 6), after the others are emitted.

DECEMBER: the circular does not appear in December, so a run in late December still reads the last one
(No. 44 of 4 December 2026, on 2026-12-20). The run line names the circular and its date; that is the
board's own state, not a failure.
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
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target
import employmentgovsc as _pdf   # the shared PDF reader, reused rather than written twice

HOST = "www.gov.za"
PAGE = f"https://{HOST}/government-jobs-week"
EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

LINK_RE = re.compile(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', re.S | re.I)
PART_RE = re.compile(r"\b(National|Provincial)\s+Government\s+jobs\b", re.I)
CIRCULAR_RE = re.compile(r"Public\s+Service\s+Vacancy\s+Circular\s+No\.?\s*(\d+)\s+of\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", re.I)
ANNEX_RE = re.compile(r"^ANNEXURE\s+[A-Z]{1,2}\b")
POST_RE = re.compile(r"^POST\s+(\d{1,3}/\d{1,4})\s*:\s*(.*)$")
LABEL_RE = re.compile(r"^(SALARY|CENTRE|REQUIREMENTS|DUTIES|ENQUIRIES|APPLICATIONS|NOTE|FOR ATTENTION|CLOSING DATE)\s*:\s*(.*)$", re.I)
CLOSE_RE = re.compile(r"^CLOSING\s+DATE\s*:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", re.I)
REF_RE = re.compile(r"\s*\bREF(?:ERENCE)?\.?\s*NO\.?\s*:?\s*(.*)$", re.I)
DEPT_RE = re.compile(r"^(?:DE?R?PARTMENT\s+OF|OFFICE\s+OF\s+THE)\b")   # «DERPARTMENT» is the circular's own typo
PROVINCE_RE = re.compile(r"^P?ROVINCIAL\s+ADM\w*ISTRATION\s*:\s*(.+)$", re.I)
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"\(?\+?\d[\d\s()\-]{7,}\d")
MONTHS = {m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], 1)}
_PACES = {}
RUN_CONTRACT = {"fields": ("title", "ledger_id", "closing_date"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[govza] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url, binary=False):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    gate(url)
    _PACES.setdefault(HOST, Pace(HOST, own=2.0)).wait()   # no Crawl-delay written; 2 s is ours
    accept = "application/pdf,*/*;q=0.8" if binary else "text/html,application/xhtml+xml,*/*;q=0.8"
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": accept})
    try:
        with _gated.urlopen(req, timeout=180) as r:
            raw = r.read()
            if binary:
                return r.getcode(), raw, dict(r.headers)
            return r.getcode(), decode_body(raw, r.headers)[0], dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, b"" if binary else "", {}
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def th(n):
    return f"{n:,}".replace(",", " ")


def text(markup):
    t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")
    return " ".join(t.split()) or None


def iso(day, month, year):
    mo = MONTHS.get((month or "").lower())
    if not mo:
        return None
    try:
        return datetime.date(int(year), mo, int(day)).isoformat()
    except ValueError:
        return None


def scrub(s, money=False):
    """`(value, took)`: an e-mail or a number in an emitted field is replaced, and named.

    A SALARY is not scrubbed for numbers: its figures are amounts («R486 501 – R573 897 per annum»), and
    on the circular of 4 December 2026 the number rule took four of them for telephones. An e-mail is
    still taken out of it.
    """
    if not s:
        return None, []
    took = []
    if MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = s if money else PHONE_RE.sub("[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return (" ".join(out.split()) or None), took


def documents_of(markup):
    """The page → (circular number, circular date ISO, [(part, url)]): the parts' addresses, never composed."""
    number = date = None
    parts, seen = [], set()
    for href, label in LINK_RE.findall(markup or ""):
        name = text(label) or ""
        c = CIRCULAR_RE.search(name)
        if c:
            number, d = c.group(1), c.group(2).split()
            date = iso(d[0], d[1], d[2])
            continue
        p = PART_RE.search(name)
        url = urllib.parse.urljoin(PAGE, htmlmod.unescape(href))
        if p and url not in seen:
            seen.add(url)
            parts.append((p.group(1).capitalize(), url))
    return number, date, parts


def entries_of(lines):
    """The document's lines → ([post], unreadable): each post with its annexure's department and closing date."""
    posts, unreadable = [], 0
    dept, province, closing, head, cur, cont = None, None, None, None, None, 0
    for line in lines:
        if ANNEX_RE.match(line):
            dept, province, closing, head, cur = None, None, None, [], None
            continue
        if head is not None and dept is None and head and (CLOSE_RE.match(line) or LABEL_RE.match(line)):
            dept, province = _department(head)  # the department is the capitals right after ANNEXURE, and ends there
        c = CLOSE_RE.match(line)
        if c:
            day = iso(*c.groups())
            if cur is not None and cur["closing_own"] is None:
                cur["closing_own"] = day
            else:
                closing = day
                for p in posts:
                    if p["annex"] is head and p["closing"] is None:
                        p["closing"] = day      # the annexure's date written after its first post
            continue
        if cur is not None and DEPT_RE.match(line) and _pdf.is_caps(line):
            dept = " ".join(line.split())       # a provincial annexure holds several departments, each under its own heading
            cur, cont = None, 3
            continue
        p = POST_RE.match(line)
        if p:
            if head is not None and dept is None:
                dept, province = _department(head)
            cur = {"no": p.group(1), "title": p.group(2), "dept": dept, "province": province, "closing": closing,
                   "closing_own": None, "salary": None, "centre": None, "contact": set(), "annex": head}
            posts.append(cur)
            cont = 0
            continue
        lab = LABEL_RE.match(line)
        if lab:
            key, val = lab.group(1).upper(), lab.group(2)
            if cur is not None and key == "SALARY" and cur["salary"] is None:
                cur["salary"] = val
            elif cur is not None and key == "CENTRE" and cur["centre"] is None:
                cur["centre"] = val
            elif cur is not None and key in ("ENQUIRIES", "APPLICATIONS", "FOR ATTENTION"):
                cur["contact"].add(key)
            cont = 3
            continue
        if cur is None:
            if head is not None and dept is None and _pdf.is_caps(line) and len(head) < 2 and not line.startswith("("):
                head.append(line)
            elif head is not None and dept is None and head:
                dept, province = _department(head)
            continue
        ref = REF_RE.search(cur["title"])
        waiting_ref = bool(ref) and not ref.group(1).strip()         # «… REF NO:» and the reference below
        wrapped = not ref and _pdf.is_caps(line)                      # the title itself ran onto a second line
        if cont < 2 and (waiting_ref or wrapped):
            cur["title"] += " " + line
            cont += 1
        else:
            cont = 3
    out = []
    for p in posts:
        title, ref = p["title"], None
        r = REF_RE.search(title)
        if r:
            title, ref = title[:r.start()], (r.group(1).strip() or None)
        p["title"] = " ".join(title.split()).strip(" :-") or None
        p["ref"] = ref
        p["closing"] = p["closing_own"] or p["closing"]
        if not p["title"] or not p["closing"]:
            unreadable += 1
            continue
        out.append(p)
    return out, unreadable


def _department(head):
    if not head:
        return None, None
    prov = PROVINCE_RE.match(head[0])
    if prov and len(head) > 1:
        return " ".join(head[1].split()), prov.group(1).strip().title()
    return " ".join(" ".join(head).split()), None


def record(doc, e):
    title, took_t = scrub(e["title"])
    centre, took_c = scrub(e["centre"])
    salary, took_s = scrub(e["salary"], money=True)
    withheld = []
    if "ENQUIRIES" in e["contact"]:
        withheld.append("contact_details")       # the officer to ask, and a number
    if e["contact"] & {"APPLICATIONS", "FOR ATTENTION"}:
        withheld.append("postal_address")        # where to send the application, sometimes an e-mail
    withheld += [n for n in sorted(set(took_t + took_c + took_s)) if n not in withheld]
    key = f"psvc-{doc['number']}:{e['no']}"
    r = {
        "source": "govza", "country": "ZA",
        "ledger_id": f"govza:{key}", "id": key,
        "post": e["no"], "title": title, "reference": e["ref"],
        "employer": e["dept"], "province": e["province"], "centre": centre, "salary": salary,
        "closing_date": e["closing"],
        "document": f"Public Service Vacancy Circular No. {doc['number']} — {doc['part']} Government jobs",
        "document_url": doc["url"], "circular_date": doc["date"],
        "withheld_fields": withheld,
    }
    if withheld_a_contact(withheld):
        r["contacts_withheld"] = True
    return r


def cmd_jobs(a):
    today = datetime.date.today().isoformat()
    code, body, _h = request(PAGE)
    if code == 404:
        die(f"{PAGE}: HTTP 404 — the page is gone", EXIT_GONE)
    if code != 200:
        die(f"{PAGE}: HTTP {code}", EXIT_PARTIAL)
    number, date, parts = documents_of(body)
    if not parts:
        die(f"{PAGE}: 200 but neither the National nor the Provincial PDF is linked — the page changed; not an empty board", EXIT_PARTIAL)
    if not number:
        die(f"{PAGE}: the parts are linked but the circular's number is not written — the page changed", EXIT_PARTIAL)
    rows, seen, closed, repeated, unreadable, read = [], set(), 0, 0, 0, []
    for part, url in parts[: a.max_documents or len(parts)]:
        code, raw, headers = request(url, binary=True)
        if code != 200:
            die(f"{url}: HTTP {code}", EXIT_PARTIAL)
        if not raw.startswith(b"%PDF"):
            die(f"{url}: no %PDF header — the part is not a PDF any more", EXIT_PARTIAL)
        pages = _pdf.pdf_lines(raw)                  # read in memory; the document is never written to disk
        if not pages:
            die(f"{url}: {th(len(raw))} B of PDF and no page of text read — a scan, or a form the reader does not know", EXIT_PARTIAL)
        entries, bad = entries_of([line for page in pages for _x, _y, line in page])
        unreadable += bad
        doc = {"number": number, "date": date, "part": part, "url": url}
        kept = 0
        for e in entries:
            r = record(doc, e)
            if r["id"] in seen:
                repeated += 1
                continue
            seen.add(r["id"])
            if r["closing_date"] < today:
                closed += 1
                continue
            rows.append(r)
            kept += 1
        read.append((part, len(pages), len(entries), kept))
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"Public Service Vacancy Circular No. {number} of {date} — the one the page links; the circular does not appear in December.")
    for part, n_pages, n_posts, kept in read:
        note(f"{part}: {th(n_pages)} page(s) of text, {th(n_posts)} post(s) read, {th(kept)} open.")
    note(f"**{th(len(rows))} emitted**; set aside: {th(closed)} whose closing day has passed, {th(repeated)} post number(s) read twice, "
         f"{th(unreadable)} with no readable title or closing date. The circular states no total.")
    note("enquiry officers, telephone numbers and application addresses are never emitted; each record names what it left in `withheld_fields`.")
    if unreadable:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="South African Government — the weekly Public Service Vacancy Circular, read from the National and Provincial PDFs the page links. Issue #2600.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the page, then each part it links (1 request each)")
    j.add_argument("--max-documents", dest="max_documents", type=int, default=0, help="stop after N parts (0 = both)")
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
