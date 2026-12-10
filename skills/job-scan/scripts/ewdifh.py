#!/usr/bin/env python3
"""Ewdifh, أي وظيفة (`www.ewdifh.com`, Saudi Arabia): announcements of public, military and company jobs,
**sorted from the university admissions, the courses and the training programmes the same lists hold**.

  ewdifh.py list [--max-age 60] [--limit N] [--with-uncertain]

THE RULES (#2092): `robots.txt` is one group, `*`, `Allow: /`. Every URL is guarded with
`agents=("claude-user",)`. 2 s between requests.

THE ROUTE: `/category/all-jobs` is the site's whole list, newest first, 20 cards a page, next page written as
`rel="next"`. A card gives the title, the organisation and an age in words («منذ أسبوعين»), no category. Each
category has its own list in the same form. So `all-jobs` is walked first, to the window, then the categories;
on 2026-12-10 each of its notices was in exactly one of them. One that is in none is named and the run exits 6.

HOW A NOTICE IS SORTED, in this order:
 1. the site's category. Courses, admission results and «others» (`general-news`: admissions, cooperative
    training) are set aside. A notice of these whose title names a post is UNCERTAIN.
 2. inside the job categories (civil, military, company, public), the title: lists of results or of accepted
    names are set aside; a programme «ending in» or «starting with» a hire (بالتوظيف) and a job fair are UNCERTAIN; «تمهير»,
    the State's traineeship, is training; a title naming a post or a military rank is a JOB; training,
    admission, course, diploma or camp is training; a title naming none of these is UNCERTAIN.
 3. the first paragraph of a job notice: when it says the post is a «تمهير» or starts with training, UNCERTAIN.
UNCERTAIN is counted and its ids are printed, never emitted as a job; `--with-uncertain` emits them with
`kind: "uncertain"`.

THE CLOSING DATE is the one the notice writes after «وينتهي» in its application line. The page's `JobPosting` has a
`validThrough`, but it was the posting date plus 13 days on 142 notices out of 142: made up, never read.
Some notices write the Hijri date alone: `closes` stays null, `closes_as_written` carries it, and the notice is
closed only when that day is past by more than the two days a calculated calendar can be wrong. With no
closing date, `--max-age` (60 days, strict) applies to the posting date.

ONE NOTICE IS ONE ROW, even for «320 وظيفة»: `positions` is that number, read in the title only, never a
multiplier. The `JobPosting`'s salary of 0, its address «SA» and its constant «Full-time» are fillers and are not read.

NEVER EMITTED: the notice's text, a contact, the application link (it names the employer's recruiter or a third party).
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

HOST = "www.ewdifh.com"
CATEGORY = f"https://{HOST}/category/"
ALL = CATEGORY + "all-jobs"
JOBS = ("civil-jobs", "military-jobs", "corporate-jobs", "public-jobs")       # `government-jobs` repeats `civil-jobs`
APART = ("general-news", "free-online-courses", "admission-results")
MAX_AGE = 60
MAX_PAGES = 60                        # a list whose pager never ends must not be walked for ever
RIYADH = datetime.timezone(datetime.timedelta(hours=3))     # no summer time

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "category", "kind", "positions", "places",
        "posted", "closes", "closes_as_written")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

RESULTS = re.compile(r"نتائج|أسماء ال|أرقام المرشح|قائمة المرشح|القائمة النهائية")
UNSURE = re.compile(r"بالتدريب|التوظيف|لقاء وظيفي|ملتقى")      # training tied to a hire, or a fair
TAMHEER = re.compile(r"تمهير")
POST = re.compile(r"وظيف[ةي]|وظائف|[لب]رتب")             # a post, or a military rank; not «توظيف»
TRAINING = re.compile(r"تدريب|قبول|دور[ةات]|دبلوم|ماجستير|معسكر|ابتعاث")
HOLDERS = re.compile(r"لحملة.*")                        # «for holders of the diploma» is a requirement, not a diploma course
MONTHS = {m: i for i, m in enumerate(("يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر",
                                      "أكتوبر", "نوفمبر", "ديسمبر"), 1)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ewdifh] {msg}", file=sys.stderr)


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
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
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


def newest_day(age, today):
    """The LATEST day a card of this age can have been posted: «منذ شهرين» is at least two calendar months ago.
    None when the words are not read. «منذ 11 شهر» is eleven months, not one."""
    m = re.match(r"منذ\s+(?:(\d+)\s+)?(\S+)", age or "")
    if not m:
        return None
    word = m.group(2)
    n = int(m.group(1)) if m.group(1) else 2 if word.endswith("ين") else 1
    if re.match(r"ثا?ني|ثوان|دقيق|دقائق|ساع", word):
        return today
    if re.match(r"يوم|أيام", word):
        return today - datetime.timedelta(days=n)
    if re.match(r"أسبوع|أسابيع", word):
        return today - datetime.timedelta(days=7 * n)
    n *= 12 if re.match(r"سن|عام|أعوام", word) else 1
    if not re.match(r"شهر|أشهر|شهور|سن|عام|أعوام", word):
        return None
    y, mo = divmod(today.year * 12 + today.month - 1 - n, 12)
    first_next = datetime.date(y + (mo == 11), (mo + 1) % 12 + 1, 1)
    return min(datetime.date(y, mo + 1, 1) + datetime.timedelta(days=today.day - 1), first_next - datetime.timedelta(days=1))


def cards(page):
    """The cards of a list, in its order; a card that does not read is None."""
    out = []
    for block in page.split('<div class="flex flex-row items-center w-full">')[1:]:
        t = re.search(r'href="(https://www\.ewdifh\.com/jobs/(\d+))"[^>]*>(.*?)</a>', block, re.S)
        if not t:
            out.append(None)
            continue
        org = re.search(r'href="https://www\.ewdifh\.com/job/org/\d+"[^>]*>(.*?)</a>', block, re.S)
        age = re.search(r'fa-clock[^>]*></i>\s*<span[^>]*>(.*?)</span>', block, re.S)
        out.append({"url": t.group(1), "id": t.group(2), "title": text(t.group(3)), "employer": (text(org.group(1)) or None) if org else None,
                    "age": text(age.group(1)) if age else None})
    return out


def next_page(page):
    m = re.search(r'<a href="([^"]+)"\s+rel="next"', page)          # an unused pager link is written with an empty href
    return htmlmod.unescape(m.group(1)) if m else None


def kind(category, title):
    """«job», «uncertain», or the name of what it is set aside as."""
    names_post = bool(POST.search(title))
    if category in APART:
        return "uncertain" if names_post and not RESULTS.search(title) and category != "admission-results" else category
    if RESULTS.search(title):
        return "results"
    if UNSURE.search(title):
        return "uncertain"
    if TAMHEER.search(title):
        return "training"
    if names_post:
        return "job"
    return "training" if TRAINING.search(HOLDERS.sub("", title)) else "uncertain"


def hijri(y, m, d):
    """The calculated (tabular) day of a Hijri date; the official one can differ by a day or two."""
    return datetime.date.fromordinal(d + (59 * (m - 1) + 1) // 2 + 354 * (y - 1) + (3 + 11 * y) // 30 + 1948439 - 1721425)


def closing(lines):
    """(date or None, the line as written or None, calculated Hijri day or None) of «… وينتهي …»."""
    for l in lines:
        if "التقديم" not in l or "وينتهي" not in l:
            continue
        end = l.split("وينتهي", 1)[1]
        g = re.search(r"\b(20\d\d)/(\d{1,2})/(\d{1,2})", end)
        w = re.search(r"(\d{1,2})\s+([^\s\d]+)\s+(20\d\d)", end)
        h = re.search(r"\b(14\d\d)/(\d{1,2})/(\d{1,2})", end)
        try:
            if g:
                return datetime.date(*map(int, g.groups())), l, None
            if w and w.group(2) in MONTHS:
                return datetime.date(int(w.group(3)), MONTHS[w.group(2)], int(w.group(1))), l, None
            if h:
                return None, l, hijri(*map(int, h.groups()))
        except ValueError:
            pass
        return None, l, None
    return None, None, None


def advert(page):
    start = page.find('class="card-body mb-3"')
    if start < 0:
        return None
    posted = re.search(r'fa-clock"></i>\s*(\d\d)-(\d\d)-(\d{4})', page)
    body = page[start:page.find("ewdifh-safety-note", start)]
    body = re.sub(r"(?s)<(script|ins|style)\b.*?</\1>", "", body[body.find(">") + 1:])
    lines = [l for l in (text(x) for x in re.split(r"<br\s*/?>|</p>|</div>", body)) if l]
    places = None
    for i, l in enumerate(lines):
        if re.match(r"(?:أماكن|مكان|مقر) العمل\s*:", l):
            places = []
            for p in [l.split(":", 1)[1]] + lines[i + 1:]:
                p = p.strip(" -.،")
                if p.endswith(":") or len(p) > 60 or ":" in p:
                    break
                if p:
                    places.append(p)
            break
    closes, written, calc = closing(lines)
    d = posted and [int(x) for x in posted.groups()]
    return {"posted": datetime.date(d[2], d[1], d[0]) if d else None, "intro": lines[0] if lines else "", "places": places or None,
            "closes": closes, "closes_as_written": written and written.strip(" -"), "hijri_close": calc}


def walk(get, url, cutoff, today):
    """The cards of one list down to the window: {id: card}, pages read, cards that do not read, last page complete?"""
    got, pages, missed, first = {}, 0, 0, url
    while url and pages < MAX_PAGES:
        code, page = get(url)
        found = cards(page) if code == 200 else []
        if not found:
            note(f"{url}: HTTP {code}, no card — not read, named here")
            return got, pages, missed, False
        pages += 1
        missed += sum(c is None for c in found)
        found = [c for c in found if c]
        for c in found:
            day = newest_day(c["age"], today)
            c["old"] = day is not None and day < cutoff
            got.setdefault(c["id"], c)
        if found and all(c["old"] for c in found):
            return got, pages, missed, True
        url = next_page(page)
        if url and not url.startswith(first + "?page="):
            note(f"{first}: its next page is written as {url} — not followed")
            return got, pages, missed, False
    return got, pages, missed, not url


def positions(title):
    m = re.search(r"(\d[\d,]*)\s+(?:وظيفة|وظائف|فرصة وظيفية)", title)
    return int(m.group(1).replace(",", "")) if m else None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.datetime.now(RIYADH).date()
    cutoff = today - datetime.timedelta(days=a.max_age)
    whole, pages, missed, complete = walk(get, ALL, cutoff, today)
    if not whole:
        die(f"{ALL}: no card — the markup changed; a misreading, not an empty board.", EXIT_PARTIAL)
    filed = {}
    for category in JOBS + APART:
        got, n, bad, ok = walk(get, CATEGORY + category, cutoff, today)
        pages, missed, complete = pages + n, missed + bad, complete and ok
        for i, c in got.items():
            if i in filed and filed[i]["category"] != category:
                note(f"{c['url']}: filed under {filed[i]['category']} and {category}; the first stands")
            filed.setdefault(i, dict(c, category=category))
    read = {i: filed.get(i, c) for i, c in whole.items() if not c["old"]}
    unfiled = sorted(i for i in read if "category" not in read[i])
    read.update({i: c for i, c in filed.items() if not c["old"]})
    counts, uncertain, unread = {}, [], []
    emitted = opened = closed = older = undated = hijri_only = not_opened = 0
    for i, c in sorted(read.items(), key=lambda x: -int(x[0])):
        if "category" not in c:
            continue
        what = kind(c["category"], c["title"])
        if what == "uncertain":
            uncertain.append(i)
        if what != "job" and not (what == "uncertain" and a.with_uncertain):
            counts[what] = counts.get(what, 0) + 1
            continue
        if a.limit and emitted >= a.limit:
            not_opened += 1
            continue
        code, page = get(c["url"])
        opened += 1
        ad = advert(page) if code == 200 else None
        if not ad or not ad["posted"]:
            unread.append(c["url"])
            note(f"{c['url']}: HTTP {code}, no notice — not read, named here")
            continue
        if what == "job" and (TAMHEER.search(ad["intro"]) or re.search("بالتوظيف|بالتدريب", ad["intro"])):
            what = "uncertain"
            uncertain.append(i)
            if not a.with_uncertain:
                counts[what] = counts.get(what, 0) + 1
                continue
        if ad["closes"] and ad["closes"] < today or ad["hijri_close"] and ad["hijri_close"] + datetime.timedelta(days=2) < today:
            closed += 1
            continue
        if not ad["closes"] and ad["posted"] < cutoff:
            older += 1
            continue
        undated += not ad["closes_as_written"]
        hijri_only += bool(ad["closes_as_written"]) and not ad["closes"]
        rec = {"source": "ewdifh", "country": "SA", "ledger_id": f"ewdifh:{i}", "id": i, "url": c["url"], "title": c["title"],
               "employer": c["employer"], "category": c["category"], "kind": what, "positions": positions(c["title"]), "places": ad["places"],
               "posted": ad["posted"].isoformat(), "closes": ad["closes"].isoformat() if ad["closes"] else None,
               "closes_as_written": ad["closes_as_written"]}
        print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
        emitted += 1
    apart = " · ".join(f"{n} {k}" for k, n in sorted(counts.items(), key=lambda x: -x[1])) or "none"
    note(f"{len(read)} notice(s) of the last {a.max_age} day(s) by the lists' own ages, {pages} list page(s); the site states no total. "
         f"Set aside, never emitted as jobs: {apart}. {opened} opened. **{emitted} emitted** · {closed} past their closing date · "
         f"{older} with no closing date and older than {a.max_age} day(s) · {len(unread)} unread"
         + (f" · {not_opened} not opened (--limit)" if not_opened else "") + (f" · {len(unfiled)} in no category" if unfiled else "")
         + f". Of the emitted, {undated} write no closing date and {hijri_only} write one that `closes` does not carry (Hijri alone).")
    if uncertain:
        note(f"{len(uncertain)} uncertain (job or training not established{', emitted with that kind' if a.with_uncertain else ', not emitted'}): "
             + " ".join(sorted(uncertain, key=int, reverse=True)))
    if unfiled:
        note("in all-jobs and in no category list, not sorted: " + " ".join(unfiled))
    if missed:
        note(f"{missed} card(s) that do not read")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if unread or missed or unfiled or not complete:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="Ewdifh: Saudi job announcements, sorted from the admissions and courses of the same lists.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the lists to the window, then each job notice once, 2 s apart (149 requests and five minutes on 2026-12-10)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE, help=f"days back the lists are read, and the limit for a notice with no closing date (default {MAX_AGE})")
    s_.add_argument("--limit", type=int)
    s_.add_argument("--with-uncertain", action="store_true", help="also open and emit the notices not established as jobs, with kind «uncertain»")
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
