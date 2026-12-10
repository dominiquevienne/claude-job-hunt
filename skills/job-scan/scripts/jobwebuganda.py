#!/usr/bin/env python3
"""JobWeb Uganda (`jobwebuganda.com`, Uganda): the written pager `/jobs/page/N/`, then each advert
opened once for its closing date. **The host asks for 30 s between requests, so the default is a
declared sample.**

  jobwebuganda.py list [--max-pages N | --full] [--max-age DAYS] [--limit N]

THE RULES (#2028): `robots.txt` is two lines, `User-agent: *` and `Crawl-delay: 30`. Nothing is
refused and the delay is honoured (`_pace` reads it). `/submit-job/`, the application form under each
advert and `admin-ajax.php` are never requested.

THE ROUTE: a list page holds 10 cards, newest first: title, URL, date. No closing date is on the card,
so each advert is one request. The default reads 3 list pages (about 33 requests, 17 minutes);
`--full` walks until a list page is wholly older than `--max-age` (60 days by default). On 2026-12-10
that was more than 11 pages, over an hour.

«Today: 606 Jobs» IS NOT TODAY'S JOBS. The same number is on pages 1, 30 and 61, and the pager it
matches ends on adverts of March 2020: it counts the published archive. It is printed beside the rows
read, and is never presented as the number of open adverts.

THE CLOSING DATE: the advert's own text («Application Deadline: 20th December 2026») is believed
first. When the text gives none, the page's `JobPosting.validThrough` is used, and `closes_from` says
which. The two can differ: the Ikaya Restaurant advert says 8 December, its `validThrough` 31 December;
the Libra International School librarian's says 18 December, its `validThrough` 6 December. So an advert
set aside by `validThrough` alone may still be open: the run names each of them.

WHAT IS NOT BELIEVED: on 9 of 9 adverts read, whatever the employer, the `JobPosting` gives the same
salary (479669 to 3426212 UGX) and the same address (KAMPALA). They are the site's defaults, and are
never emitted. `location`, `employment_type` and `openings` come from the advert's own labelled lines.

NEVER EMITTED: an advert past its closing date; one with no date at all and older than `--max-age`;
tenders, scholarships, job-seeker posts, adult adverts; a round-up that links to several adverts. Each
class is counted. The text of an advert is not emitted, only its length.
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

import _withheld
from _decode import decode_body
from _ldjson import postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobwebuganda.com"
BASE = f"https://{HOST}"
LIST = BASE + "/jobs/"
SAMPLE_PAGES, MAX_AGE = 3, 60
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
COMMON = {"limited", "ltd", "plc", "uganda", "ug", "the", "company", "group", "and", "of", "for", "services", "solutions",
          "international", "global", "at", "in", "to"}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s().\-/]{6,}\d")

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "employer_in_text", "category", "location",
        "employment_type", "openings", "posted", "closes", "closes_from", "closes_as_written", "valid_through",
        "description_chars", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobwebuganda] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)   # the host's written 30 s is longer, and the longer wins


def fetch(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        note(f"{url}: {type(e).__name__}: {e}")
        return 0, ""


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    """(the value without an e-mail or a telephone number, the names of what left)."""
    took = []
    if s and MAIL_RE.search(s):
        took.append("email")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if _withheld.is_date(m.group(0)) else "[telephone withheld]", s or "")
    if out != (s or ""):
        took.append("telephone")
    return (out or None), took


# «20th December 2026», «23 rd October 2026», «25th June, 2026» · «December 20, 2026» · «20/12/2026»
DATE = (r"(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:of\s+)?([a-z]{3})[a-z]*\.?,?\s*(\d{4})"
        r"|([a-z]{3})[a-z]*\.?\s+(\d{1,2})\s*(?:st|nd|rd|th)?,?\s+(\d{4})"
        r"|(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})")
LABEL = re.compile(r"(?i)\b(?:deadline|closing date|closes on|(?:not|no) later than|on or before)\b")


def a_date(s):
    """The first real date written in `s`, with the words it is written in; (None, None) without one."""
    for m in re.finditer(DATE, (s or "").lower()):
        g = m.groups()
        try:
            if g[0] and g[1] in MONTHS:
                return datetime.date(int(g[2]), MONTHS[g[1]], int(g[0])), s[m.start():m.end()]
            if g[3] and g[3] in MONTHS:
                return datetime.date(int(g[5]), MONTHS[g[3]], int(g[4])), s[m.start():m.end()]
            if g[6]:
                return datetime.date(int(g[8]), int(g[7]), int(g[6])), s[m.start():m.end()]
        except ValueError:
            continue
    return None, None


def deadline(flat):
    """(date, as written, labels met). Two different deadlines in one text: the LATEST, so that an open
    advert is never hidden by the earlier one."""
    found, labels = [], 0
    for m in LABEL.finditer(flat):
        labels += 1
        d, written = a_date(flat[m.end():m.end() + 60])
        if d:
            found.append((d, written))
    return (*max(found, key=lambda x: x[0]), labels) if found else (None, None, labels)


def set_aside(title):
    """The class a title puts outside «a vacancy», or None. A post that WORKS on tenders is a vacancy."""
    t = title.lower()
    work = re.search(r"\b(?:officer|manager|coordinator|assistant|specialist|administrator|executive|head|lead|clerk)\b", t)
    if re.search(r"\b(?:invitation to (?:bid|tender)|request for (?:proposals?|quotations?|bids?)|rfp|rfq|call for (?:bids|tenders)"
                 r"|expressions? of interest)\b", t) or (re.search(r"\btenders?\b", t) and not work):
        return "tender"
    if re.search(r"\b(?:scholarships?|bursar(?:y|ies))\b", t) and not work:
        return "scholarship"
    if re.search(r"\b(?:i am looking|job ?seeker|(?:looking|searching) for (?:a )?(?:job|work|employment)|seeking (?:a )?(?:job|employment))\b", t):
        return "job seeker"
    if re.search(r"\b(?:escorts?|porn\w*|sex workers?|adult (?:content|models?|entertainment))\b", t) and not work:
        return "adult"
    return None


def cards(page):
    """One dict per card; None for a card that does not read, so it can be counted."""
    out = []
    for block in re.findall(r'(?s)<li class="job(?: [^"]*)?">(.*?)</li>', page):
        t = re.search(r'(?s)<strong><a href="(https://jobwebuganda\.com/jobs/[^"/]+/)">(.*?)</a></strong>', block)
        d = re.search(r'<span class="year">\s*(\d{1,2})/([A-Za-z]{3})/(\d{4})', block)
        posted = a_date(" ".join(d.groups()))[0] if d else None
        out.append({"url": t.group(1), "title": text(t.group(2)), "posted": posted} if t and posted else None)
    return out


def read_ad(page):
    """What one advert's page says, or None when it is not an advert's page."""
    pid = re.search(r"\bpostid-(\d+)\b", page)
    body = re.search(r'(?s)<h1 class="how-to-apply">Job Description</h1>(.*?)(?:<div class="details">|<div id="apply_form"|<!-- details list)', page)
    if not pid or not body:
        return None
    s = re.sub(r"(?s)<(script|style|svg)\b.*?</\1>", " ", body.group(1))
    s = re.sub(r"(?s)<div class='heateorSssClear'>.*?<section id=\"listing-fields\">", "<br>", s)
    description = text(s.split('<h1 class="how-to-apply">Method of Application')[0])
    lines = [x for x in (text(x) for x in re.split(r"(?i)<br\s*/?>|</(?:p|li|div|h[1-6]|td|tr)>", s)) if x]
    flat = " ".join(lines)

    def site(label):
        m = re.search(rf'(?s)<li id="topss"><b>{label}:</b>(.*?)</li>', page)
        return text(m.group(1)) or None if m else None

    def labelled(label):
        return next((m.group(1).strip() for x in lines for m in [re.match(rf"(?i)(?:{label})\s*:\s*(\S.{{0,159}})$", x)] if m), None)

    posting = next((p for p in postings(page) if isinstance(p, dict)), {})
    try:
        valid = datetime.date.fromisoformat(str(posting.get("validThrough") or "")[:10])
    except ValueError:
        valid = None
    closes, written, labels = deadline(flat)
    n = re.match(r"\d+", labelled(r"number of (?:vacancies|positions)|vacancies|positions") or "")
    return {"id": pid.group(1), "employer": site("Company"), "category": site("Job category"),
            "location": labelled(r"(?:work |job )?locations?|duty stations?"), "employment_type": labelled("employment type"),
            "openings": int(n.group(0)) if n else None, "closes": closes, "closes_as_written": written,
            "deadline_unread": bool(labels) and closes is None, "valid": valid, "flat": flat,
            "description_chars": len(description), "adverts_linked": len(re.findall(r"(?i)read details", flat))}


def named_in(employer, flat):
    """Does the advert's own text hold a significant word of the employer the site names?"""
    words = re.findall(r"[a-z0-9]+", (employer or "").lower())
    words = [w for w in words if w not in COMMON and len(w) > 1] or words
    return bool(set(words) & set(re.findall(r"[a-z0-9]+", flat.lower())))


def title_openings(title):
    m = re.search(r"(?i)\(\s*(\d{1,3})\s+(?:positions?|vacanc(?:y|ies)|openings?|slots?|posts?)\s*\)|\bx\s?(\d{1,3})\b", title)
    return int(m.group(1) or m.group(2)) if m else None


def record(c, ad, in_text):
    """The emitted record of one open advert: the card `c`, and what its page says."""
    took, clean = [], {}
    for k, v in (("title", c["title"]), ("employer", ad["employer"]), ("location", ad["location"]),
                 ("employment_type", ad["employment_type"])):
        clean[k], t = scrub(v)
        took += [x for x in t if x not in took]
    closes, in_title = ad["closes"] or ad["valid"], title_openings(c["title"])
    r = {
        "source": "jobwebuganda", "country": "UG", "ledger_id": f"jobwebuganda:{ad['id']}", "id": ad["id"], "url": c["url"],
        "title": clean["title"], "employer": clean["employer"], "employer_in_text": in_text, "category": ad["category"],
        "location": clean["location"], "employment_type": clean["employment_type"],
        "openings": in_title if in_title is not None else ad["openings"],
        "posted": c["posted"].isoformat(), "closes": closes.isoformat() if closes else None,
        "closes_from": "text" if ad["closes"] else "validThrough" if closes else None,
        "closes_as_written": ad["closes_as_written"],
        "valid_through": ad["valid"].isoformat() if ad["valid"] else None,
        "description_chars": ad["description_chars"],
        "withheld_fields": took,
    }
    if withheld_a_contact(took):
        r["contacts_withheld"] = True
    return r


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    emitted = read = opened = missed = closed_text = old = undated_kept = roundups = not_opened = 0
    aside, seen, unread, other_employer, vague, closed_page = {}, set(), [], [], [], []
    stated, total, n, pages, stop = None, 1, 1, 0, None
    while stop is None:
        url = LIST if n == 1 else f"{BASE}/jobs/page/{n}/"
        code, page = get(url)
        found = cards(page) if code == 200 else []
        if not found:
            if n == 1:
                die(f"{url}: HTTP {code}, no card — the list did not read; this is not an empty board.", EXIT_PARTIAL)
            unread.append(url)
            note(f"{url}: HTTP {code}, no card — not read, named here")
            break
        pages += 1
        if n == 1:
            m = re.search(r"Today:\s*<span>\s*([\d,]+)\s*</span>\s*Jobs", page)
            stated = int(m.group(1).replace(",", "")) if m else None
        missed += found.count(None)
        rows = [c for c in found if c and c["url"] not in seen]
        for c in rows:
            seen.add(c["url"])
            read += 1
            kind = set_aside(c["title"])
            if kind:
                aside[kind] = aside.get(kind, 0) + 1
                continue
            if a.limit and emitted >= a.limit:
                not_opened += 1
                continue
            code, markup = get(c["url"])
            opened += 1
            ad = read_ad(markup) if code == 200 else None
            if ad is None:
                unread.append(c["url"])
                note(f"{c['url']}: HTTP {code}, " + ("no advert on the page" if code == 200 else "not served") + " — not read, named here")
                continue
            if ad["adverts_linked"] > 1:
                roundups += 1
                continue
            if ad["deadline_unread"]:
                vague.append(ad["id"])
            closes = ad["closes"] or ad["valid"]
            if closes and closes < today:
                if ad["closes"]:
                    closed_text += 1
                else:
                    closed_page.append(ad["id"])
                continue
            if not closes:
                if c["posted"] < cut:
                    old += 1
                    continue
                undated_kept += 1
            in_text = named_in(ad["employer"], ad["flat"])
            if not in_text:
                other_employer.append(ad["id"])
            rec = record(c, ad, in_text)
            print(json.dumps({k: rec[k] for k in KEEP if k in rec}, ensure_ascii=False), flush=True)
            emitted += 1
        written = {int(x) for x in re.findall(r'class="(?:next )?page-numbers" href="https://jobwebuganda\.com/jobs/page/(\d+)/"', page)}
        total = max(written | {n, total})
        if rows and all(c["posted"] < cut for c in rows):
            stop = f"page {n} is wholly older than {a.max_age} days"
        elif n + 1 not in written:
            stop = f"page {n} writes no next page"
        elif a.limit and emitted >= a.limit:
            stop = "--limit reached"
        elif not a.full and n >= (a.max_pages or SAMPLE_PAGES):
            stop = "SAMPLE"
        n += 1
    closed = closed_text + len(closed_page)
    asides = " · ".join([f"{k} {v}" for k, v in sorted(aside.items())] + [f"round-up {roundups}"])
    scope = f"{pages} list page(s) of {total}"
    if stop == "SAMPLE":
        scope += " — a SAMPLE (`--full` walks until a page is wholly older than the cut; the host asks for 30 s between requests)"
    elif stop:
        scope += f", stopped because {stop}" if stop != "--limit reached" else ", stopped by --limit"
    note(f"{scope}; {read} row(s) read, {opened} opened: **emitted {emitted} · closed set aside {closed}** ({closed_text} by the "
         f"advert's own text, {len(closed_page)} by the page's validThrough alone) · no closing date and older than {a.max_age} days: "
         f"{old} · set aside: {asides} · not read {len(unread)} · not opened under --limit {not_opened} · cards that do not read {missed}.")
    if stated is None:
        note("the list states no «Today: N Jobs» — no witness this run.")
    else:
        note(f"the site states «Today: {stated} Jobs»: the published archive, every age, not the open adverts. {read} of these {stated} "
             f"rows were read, " + ("equal." if read == stated else f"{stated - read} were not."))
    if closed_page:
        note(f"closed by validThrough alone, which can be earlier than the employer's date — some may still be open: {', '.join(closed_page)}.")
    if undated_kept:
        note(f"{undated_kept} emitted with no closing date anywhere, posted at most {a.max_age} days ago.")
    if vague:
        note(f"{len(vague)} advert(s) speak of a deadline with no date this reads (validThrough used instead): {', '.join(vague)}.")
    if other_employer:
        note(f"{len(other_employer)} emitted whose text never names the employer the site gives (`employer_in_text` false): "
             f"{', '.join(other_employer)}.")
    if not emitted and not unread and not missed:
        note(f"0 emitted and everything in scope was read: all {read} row(s) are closed or set aside. That is the state of these pages.")
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JobWeb Uganda: the written pager, each advert opened for its closing date, 30 s a request.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list and its written pages, newest first; each advert opened once")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--max-pages", type=int, help=f"sample size in list pages of 10 (default {SAMPLE_PAGES}, about 17 minutes)")
    g.add_argument("--full", action="store_true", help="walk until a list page is wholly older than --max-age (over an hour)")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"how far back --full walks, and the age limit of an advert with no closing date (default {MAX_AGE} days)")
    s.add_argument("--limit", type=int, help="stop opening adverts once this many are emitted")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
