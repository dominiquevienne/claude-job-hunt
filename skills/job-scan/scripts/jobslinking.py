#!/usr/bin/env python3
"""JobsLinking (`jobslinking.com`, Uganda), a WordPress job blog: the posts of its two job categories,
newest first, through the read API its pages declare. **One post = one row; tenders, scholarships and
round-ups are counted apart and never emitted.**

  jobslinking.py list [--full] [--max-pages N] [--max-age DAYS] [--limit N]

THE RULES (#2030): `robots.txt` has one `*` group; it refuses `/wp-admin/` and nothing else. 2 s between
requests.

THE ROUTE: every page links `/wp-json/` in its head (`rel="https://api.w.org/"`), and that index declares
`/wp/v2/categories` and `/wp/v2/posts` with their arguments (`categories`, `per_page`, `page`, `orderby`,
`order`). No key, no nonce. It returns the same posts as `/find-a-job/` (276 pages of 20 on 2026-12-10),
100 at a time and with their text, so no post is opened one by one. The categories are found by their
slug: `jobs-in-uganda` and `jobs-abroad`. The tender, scholarship and blog categories are never requested;
their own counts are printed.

THE STOP: the list is ordered by publication date, newest first, and the run checks that order. It stops
after the first page that is wholly older than `--max-age` (60 days). **What this can miss: an older post
whose own closing date is still to come.** `--full` reads every page and prints how many such posts it
found. If the order does not hold, the stop is switched off.

WHAT IS EMITTED: a post whose closing date, read in its text, is today or later. With no closing date,
only when it is at most `--max-age` days old. «(2 Positions)» or «Over 52 Jobs» is the field `openings`,
never a multiplier.

THE COUNTRY is read in the post: its «Location» or «Duty Station» line first, then its title. Only when
neither names a country does a `jobs-in-uganda` post take UG from its category, and not if its text names
another country and never Uganda. Several countries: `country` is null and `countries_named` lists them.

The post's text is never emitted, only its length. E-mails and telephones are cut from the emitted fields.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import calendar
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
from _ua import UA
from _withheld import is_date, taken, withheld_a_contact
import _withheld
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "jobslinking.com"
API = f"https://{HOST}/wp-json/wp/v2"
CATEGORIES = API + "/categories?per_page=100"
POSTS = API + "/posts?categories={ids}&per_page=100&orderby=date&order=desc&page={n}"
HOME, ABROAD = "jobs-in-uganda", "jobs-abroad"
MAX_AGE = 60
FAR = 180            # days after the posting beyond which a date is not a closing date

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# The ONLY keys a record leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "country_basis", "countries_named", "ledger_id", "id", "url", "title", "employer",
        "employer_in_text", "category", "location", "openings", "openings_as_written", "posted", "closes",
        "closes_as_written", "description_chars", "withheld_fields", "contacts_withheld")

RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}

# Names read in a location line or a title. A place stands for its country.
COUNTRIES = {
    # Masaka and Busia are left out: Rwanda and Kenya have one too
    "UG": "uganda|ug|kampala|entebbe|jinja|mbarara|gulu|mbale|arua|wakiso|mukono|lira|soroti|hoima|fort portal|kasese|moroto|"
          "kabale|masindi|tororo|mpigi|luweero|kabarole|karamoja|yumbe|adjumani|kitgum|iganga|ntinda|naalya|buikwe|lugazi|"
          "nakaseke|nakasongola|kyankwanzi|kiboga|kayunga|mityana|mubende|rakai|kyotera|lwengo|sembabule|bushenyi|ntungamo|"
          "rukungiri|kanungu|kisoro|ibanda|kiruhura|kamuli|bugiri|pallisa|bukedea|katakwi|amuria|kotido|kaabong|abim|"
          "nakapiripirit|amudat|napak|apac|oyam|dokolo|agago|lamwo|amuru|nwoya|nebbi|zombo|maracha|koboko|obongi|terego|"
          "bundibugyo|ntoroko|kyenjojo|kyegegwa|kamwenge|kitagwenda|kikuube|buliisa|kiryandongo|kagadi|kibaale|kakumiro|isingiro|madi.okollo|mayuge",
    "KE": "kenya|nairobi|mombasa|kisumu|thika|ruiru", "TZ": "tanzania|dar es salaam|arusha|dodoma|zanzibar|mwanza",
    "RW": "rwanda|kigali", "BI": "burundi|bujumbura", "SS": "south sudan|juba", "SD": "sudan|khartoum",
    "CD": "democratic republic of the congo|democratic republic of congo|drc|dr congo|goma|kinshasa|bunia",
    "ET": "ethiopia|addis ababa", "SO": "somalia|mogadishu|somaliland|hargeisa", "NG": "nigeria|lagos|abuja", "GH": "ghana|accra",
    "ZM": "zambia|lusaka", "MW": "malawi|lilongwe", "ZW": "zimbabwe|harare", "ZA": "south africa|johannesburg|cape town|pretoria",
    "MZ": "mozambique|maputo", "SN": "senegal|dakar", "CI": "cote d.ivoire|côte d.ivoire|ivory coast|abidjan",
    "SL": "sierra leone|freetown", "LR": "liberia|monrovia", "CM": "cameroon", "EG": "egypt|cairo", "MA": "morocco",
    "AE": "united arab emirates|uae|dubai|abu dhabi", "QA": "qatar|doha", "SA": "saudi arabia|riyadh", "JO": "jordan|amman",
    "IQ": "iraq|erbil", "GB": "united kingdom|uk|england|london", "US": "united states|usa|washington", "CH": "switzerland|geneva",
    "DE": "germany|berlin|bonn", "FR": "france|paris", "NL": "netherlands|the hague|amsterdam", "BE": "belgium|brussels",
    "IT": "italy|rome", "DK": "denmark|copenhagen", "CA": "canada|ottawa", "CN": "china|beijing", "IN": "india|new delhi",
    "HR": "croatia|zagreb", "MX": "mexico",
}
NAMES = {iso: re.compile(rf"(?i)(?<![\w.@])(?:{names})(?!\w)") for iso, names in COUNTRIES.items()}

MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
_MON = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
_SEP = r"[\s,./–—-]*"
DATE = (rf"(?:\d{{1,2}}\s*(?:st|nd|rd|th)?{_SEP}(?:(?:day\s+)?of\s+)?{_MON}(?:{_SEP}20\d\d)?"
        rf"|{_MON}{_SEP}\d{{1,2}}(?:st|nd|rd|th)?(?!\d)(?:{_SEP}20\d\d)?"
        r"|20\d\d[/.-]\d{1,2}[/.-]\d{1,2}"
        r"|\d{1,2}(?:st|nd|rd|th)?\s*[/.-]\s*\d{1,2}\s*[/.-]\s*(?:20)?\d\d(?!\d)(?:\s*\(mm/dd)?)")
# what may stand between «Deadline» and its date: punctuation, a weekday, an hour, a few connecting words
_GAP = (r"(?:[\s:;,.*()|–—-]|\b(?:for|of|to|the|this|is|are|on|by|and|receiving|receipt|received|submission|submissions|submitting|"
        r"submitted|submit|applications?|apply(?:ing)?|advert(?:isement)?|receive|job|position|cv|documents|only|pdf|format|from|"
        r"uk|utc|gmt|midday|(?:two|three|four|\d)\s+weeks|all|it|through|postal|address|at|or|before|not|no|later|than|latest|time|date|midnight|noon|close|"
        r"business|cob|eat|will|be|end|set|close[sd]?|day|night|"
        r"(?:mon|tues?|wed(?:nes)?|thu(?:rs)?|fri|sat(?:ur)?|sun)(?:day)?)\b"
        r"|\d{1,2}(?:\s?[:.]\d\d){0,2}\s*(?:a\.?m\.?|p\.?m\.?|hours|hrs|noon|midnight)\b|\b\d\d:?\d\d\s*(?:hours|hrs)\b|\d{1,2}[:.]\d\d\b){0,40}?")
STRONG = re.compile(rf"(?i)(?:deadline|dateline|closing(?:\s+(?:date|time))?(?:/date)?|last\s+date|valid\s+until|\bexpires?|\bclosure\s+date|\bclos(?:es?|ing|ed)\s+on|\bapplications?\s+clos(?:es?|ing)"
                    rf"|\bend\s+date|\bexpiry\s+date|\bapply\s+(?:by|before)|\blater\s+than|\bon\s+or\s+before|\blatest(?:\s+by)?)\b{_GAP}({DATE})")
WEAK = re.compile(rf"(?i)\b(?:appl\w+|submi\w+|send|cv|e-?mail\w*|reach|received?)\b[^\n]{{0,160}}?\b(?:by|before|until)\b{_GAP}({DATE})")
BEFORE_ALL = re.compile(rf"(?i)({DATE})[\s,;.]*(?:\d{{1,2}}[:.]\d\d\s*[ap]m[\s.]*)?all\s+applications?\b")

LOCATION = re.compile(r"(?i)^\W*(?:\d+\.\s*)?(?:[a-z]+ ){0,3}?(?:locations?|duty\s+stations?|work\s+station|place\s+of\s+work)"
                      r"\s*(?:/\s*base)?\s*:\s*(.*)$")
# «Tender Officer», «Bid Manager» and «School Bursar» are jobs: the word alone decides nothing
TENDER = re.compile(r"(?i)^\W*(?:(?:rf[qp]|eoi|itb|ifb)\b|(?:tenders?|bids?)\s*(?:for\b|notice\b|invitation\b|no\b|[:–—])"
                    r"|invitation\s+(?:to|for)\s+(?:bid|tender)s?\b|expressions?\s+of\s+interest\b"
                    r"|requests?\s+for\s+(?:quotations?|proposals?|expressions?)\b|(?:pre-?qualification|provision|supply)\s+of\b)")
SCHOLARSHIP = re.compile(r"(?i)\bscholarships\b|\bfully[\s-]funded\b|\bscholarship(?:\s+(?:program\w*|award|opportunit\w+|scheme|call|20\d\d)|\s*$)")
SEEKER = re.compile(r"(?i)\b(?:(?:seeking|looking\s+for)\s+(?:a\s+|an\s+)?(?:job|employment|work)|job\s+seeker\s+profile)\b")
SPAM = re.compile(r"(?i)casino|betting\s+(?:site|app)|\bslots?\s+online|escort|_\w+_\w+_")
_CUT = re.compile(r"(?i)\s[–—-]\s|[–—]\s*|-\s|\s-|\s+at\s+")      # what stands between the role and the employer
_COUNT = r"(?:(?:over|more\s+than|about)\s+)?\d{1,3}\s*\+?\s*(?:job\s+)?(?:positions?|vacanc(?:y|ies)|jobs|posts?|slots?|openings?|opportunities)"

MAIL = re.compile(r"[\w.+-]+\s?@\s?[\w-]+(?:\.[\w-]+)+")
PHONE = _withheld.phone(r"\+?\(?\d[\d\s()./-]{7,}\d")


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[jobslinking] {msg}", file=sys.stderr)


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
    """(HTTP code, text, the `X-WP-Total` header or None)."""
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "application/json", "Accept-Language": "en"})
    try:
        with _gated.urlopen(req, timeout=90) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0], r.headers.get("X-WP-Total")
    except urllib.error.HTTPError as e:
        return e.code, "", None
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def rows(body):
    try:
        data = json.loads(body)
    except ValueError:
        return None
    return data if isinstance(data, list) else None


def flat(s):
    return re.sub(r"[\s​ ﻿]+", " ", s).strip()


def lines(markup):
    """The text, one line per block: inline tags vanish, so «14<sup>th</sup>» and «1</b><b>7th» stay whole."""
    s = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", markup or "")
    s = re.sub(r"(?i)<br\s*/?>|</?(?:p|li|div|h[1-6]|td|th|tr|ul|ol|table|section|button)\b[^>]*>", "\n", s)
    s = htmlmod.unescape(re.sub(r"<[^>]+>", "", s))
    return [x for x in (flat(unicodedata.normalize("NFKC", x)) for x in s.split("\n")) if x]    # «𝗗𝗲𝗮𝗱𝗹𝗶𝗻𝗲» is «Deadline»


def a_date(s, posted=None):
    """A date as the posts write it. With no year, the first such day on or after the day of posting."""
    s = flat(s or "").lower()
    y = None
    m = re.search(r"\b(20\d\d)[/.-](\d{1,2})[/.-](\d{1,2})\b", s)
    n = re.match(r"(\d{1,2})(?:st|nd|rd|th)?\s*[/.-]\s*(\d{1,2})\s*[/.-]\s*((?:20)?\d\d)", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    elif n:
        d, mo, y = int(n.group(1)), int(n.group(2)), 2000 + int(n.group(3)) % 100     # day first, as Uganda writes it
        # month first when the post says so, when the day first is impossible, or when only the month first falls in the
        # 90 days after the posting («02/06/2026» in a post of 26 January)
        near = lambda a, b: posted and a <= 12 and b <= 31 and 0 <= (datetime.date(y, a, min(b, 28)) - posted).days <= 90
        if "(mm/dd" in s or mo > 12 or (not near(mo, d) and near(d, mo)):
            d, mo = mo, d
    else:
        mon, rest = re.search(_MON, s), re.sub(r"20\d\d", " ", s)
        day, year = re.search(r"\d{1,2}", rest), re.search(r"20\d\d", s)
        if not mon or not day:
            return None
        d, mo, y = int(day.group()), MONTHS[mon.group()[:3]], int(year.group()) if year else None
    if not 1 <= mo <= 12 or not 1 <= d <= 31 or (y is None and posted is None):
        return None
    whole = lambda yy: datetime.date(yy, mo, min(d, calendar.monthrange(yy, mo)[1]))     # «31 November» is its last day
    if y is None:
        return whole(posted.year) if whole(posted.year) >= posted else whole(posted.year + 1)
    return whole(y)


def closing(text, posted):
    """(date, as written): the latest date that follows «deadline», «closing date» and the like; failing
    those, one that follows «send … by» or stands before «All applications …». A date more than FAR days after the
    posting is the end of a contract or a slip of the year («End date: 30 June 2027»), not a closing date."""
    for rx in (STRONG, WEAK, BEFORE_ALL):
        found = [(d, m.group(1)) for m in rx.finditer(text) for d in [a_date(m.group(1), posted)]
                 if d and (d - posted).days <= FAR]
        if found:
            return max(found)
    return None, None


def countries_in(s):
    """ISO codes named in `s`, in order. «South Sudan» is not Sudan."""
    hits = []
    for iso, rx in NAMES.items():
        for m in rx.finditer(s or ""):
            if iso == "SD" and re.search(r"(?i)south\s$", s[:m.start()]):
                continue
            hits.append((m.start(), iso))
            break
    return [iso for _, iso in sorted(hits)]


def location_of(L):
    for i, x in enumerate(L):
        m = LOCATION.match(x)
        if m:
            v = m.group(1).strip(" *:") or (L[i + 1] if i + 1 < len(L) else "")
            if v:
                return v[:160]
    return None


def country_of(title, location, text, home):
    """(country or None, what it was read on, every country named there)."""
    if location:
        # «Kampala, with regular travel to Nairobi»: the job is where the line starts
        named = countries_in(re.split(r"(?i)\b(?:with|travel\w*|open\s+to)\b", location)[0])
        if named:
            return (named[0] if len(named) == 1 else None), "location line", named
    # «Embassy of Belgium», «Cairo Bank», «Geneva Global»: an employer's name, not a place
    named = countries_in(re.sub(r"(?i)\b(?:embassy|high\s+commission|consulate)\s+of\s+(?:the\s+)?\w+|\bcairo\s+bank|\bgeneva\s+global", " ", title))
    if named and (home or named != ["UG"]):              # an «abroad» post of a Ugandan employer is not in Uganda
        # in the Ugandan category a foreign name alone («China Forestry») may be the employer's: named, not believed
        sure = len(named) == 1 and (not home or named == ["UG"])
        return (named[0] if sure else None), "title", named
    if not home:
        return None, None, []
    named = countries_in(text)
    if named and "UG" not in named and not re.search(r"(?i)\bugandan?s?\b", text):
        return None, "text names another country and never Uganda", named
    return "UG", "category", []


def is_roundup(title):
    """Vacancies in the plural and no employer named: an index of several employers, not a post."""
    e = employer_of(title)
    return (bool(re.search(r"(?i)\b(?:jobs|vacancies|opportunities)\b", title))
            and (e is None or bool(re.fullmatch(r"(?i)(?:in\s+)?uganda|kampala|week\b.*|.*\b20\d\d|various.*|(?:multiple|different|several)\s+\w+", e))))


def employer_of(title):
    """The employer as the title writes it: «role – employer», «role (employer)», «N jobs at employer»."""
    t = re.sub(rf"(?i)\s*\(\s*(?:{_COUNT}|\d{{1,2}}|multiple\s+positions|several\s+positions)\s*\)", "", title).strip(" .–—-")
    t = re.sub(r"\s*\(\s*$", "", t)
    if t.count("(") > t.count(")"):                      # «… (Uganda Tea Corporation Limited»
        t += ")"
    m = re.search(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*$", t) if t.endswith(")") else None
    if m and m.start() > 0:
        inner = m.group(1).strip()
        if re.search(r"[a-z]", inner) and len(inner) > 3 and not re.fullmatch(r"(?i)remote|hybrid|full[\s-]time|part[\s-]time|contract", inner):
            return inner
        head = _CUT.split(t[:m.start()].strip())
        return f"{head[-1].strip()} ({inner})" if len(head) > 1 else (inner or None)
    parts = _CUT.split(t)
    return parts[-1].strip() or None if len(parts) > 1 else None


def in_text(name, text):
    words = [w for w in re.findall(r"\w{3,}", (name or "").lower())
             if w not in ("uganda", "limited", "ltd", "the", "and", "company", "group", "bank", "international", "services", "africa")]
    low = text.lower()
    return any(w in low for w in words) if words else None


def openings_of(title):
    m = re.search(rf"(?i)\b{_COUNT}\b", title) or re.search(r"\(\s*\d{1,2}\s*\)", title)
    return (int(re.search(r"\d+", m.group()).group()), m.group()) if m else (None, None)


def scrub(s):
    if not s:
        return s
    s = MAIL.sub("[e-mail withheld]", s)
    # nine digits at least: «2026 - 2027» is not a telephone
    return PHONE.sub(lambda m: m.group() if is_date(m.group()) or len(re.findall(r"\d", m.group())) < 9 else "[telephone withheld]", s)


def aside(title, slugs):
    """Why a post of the job list is not a job, or None."""
    if "bids-tenders" in slugs or TENDER.search(title):
        return "tenders"
    if any("scholar" in s for s in slugs) or SCHOLARSHIP.search(title):
        return "scholarships"
    if SEEKER.search(title):
        return "seeking a job"
    if SPAM.search(title):
        return "spam"
    if is_roundup(title):
        return "round-ups"
    return None


def cmd_list(a, get=None, today=None):
    get = get or fetch
    today = today or datetime.date.today()
    cut = today - datetime.timedelta(days=a.max_age)
    code, body, _ = get(CATEGORIES)
    cats = {c.get("slug"): c for c in rows(body) or [] if isinstance(c, dict)} if code == 200 else {}
    if HOME not in cats:
        die(f"{CATEGORIES}: HTTP {code}, no category «{HOME}» — the API changed; a misreading, not an empty blog.")
    if ABROAD not in cats:
        note(f"no category «{ABROAD}» any more: only «{HOME}» is read")
    slug = {c["id"]: s for s, c in cats.items()}
    ids = ",".join(str(cats[s]["id"]) for s in (HOME, ABROAD) if s in cats)

    seen, unread, why = set(), [], dict.fromkeys(("tenders", "scholarships", "seeking a job", "spam", "round-ups"), 0)
    emitted = closed = old = missed = before_posting = late_open = undated = held = 0
    by_country, stated, n, last, prev, ordered, stop = {}, None, 1, 1, None, True, "the list's last page"
    while n <= last:
        url = POSTS.format(ids=ids, n=n)
        code, body, total = get(url)
        posts = rows(body) if code == 200 else None
        if not posts:
            if n == 1:
                die(f"{url}: HTTP {code}, no post — a misreading, not an empty blog.")
            unread.append(n)
            note(f"{url}: HTTP {code}, not read")
            if len(unread) >= 3:
                stop = "three pages that do not read"
                break
            n += 1
            continue
        if total and str(total).isdigit():
            stated = int(total)
            last = -(-stated // 100)
        dates = []
        for p in posts:
            try:
                pid, url_, title = p["id"], p["link"], flat(htmlmod.unescape(re.sub(r"<[^>]+>", "", p["title"]["rendered"])))
                posted = datetime.date.fromisoformat(p["date"][:10])
                L, slugs = lines(p["content"]["rendered"]), [slug.get(c, "") for c in p["categories"]]
            except (KeyError, TypeError, ValueError):
                missed += 1
                continue
            dates.append(posted)
            ordered = ordered and (prev is None or p["date"] <= prev)
            prev = p["date"]
            if pid in seen:
                continue
            seen.add(pid)
            kind = aside(title, slugs)
            if kind:
                why[kind] += 1
                continue
            text = " ".join(L)
            closes, written = closing(text, posted)
            if closes and closes < posted:
                before_posting += 1
            if closes and closes < today:
                closed += 1
                continue
            if not closes and posted < cut:
                old += 1
                continue
            late_open += posted < cut
            undated += closes is None
            if a.limit and emitted >= a.limit:
                held += 1
                continue
            home, location, employer = HOME in slugs, location_of(L), employer_of(title)
            country, basis, named = country_of(title, location, text, home)
            count, count_written = openings_of(title)
            rec = {"source": "jobslinking", "country": country, "country_basis": basis, "countries_named": named,
                   "ledger_id": f"jobslinking:{pid}", "id": str(pid), "url": url_, "title": scrub(title), "employer": scrub(employer),
                   "employer_in_text": in_text(employer, text), "category": HOME if home else ABROAD, "location": scrub(location),
                   "openings": count, "openings_as_written": count_written, "posted": posted.isoformat(),
                   "closes": closes.isoformat() if closes else None, "closes_as_written": written, "description_chars": len(text)}
            rec["withheld_fields"] = taken(rec)
            rec["contacts_withheld"] = withheld_a_contact(rec["withheld_fields"])
            print(json.dumps({k: rec.get(k) for k in KEEP}, ensure_ascii=False))
            emitted += 1
            by_country[country or "not established"] = by_country.get(country or "not established", 0) + 1
        if a.max_pages and n >= a.max_pages:
            stop = f"--max-pages {a.max_pages}, a SAMPLE" if n < last else stop
            break
        if not a.full and ordered and dates and max(dates) < cut:
            stop = f"page {n}, wholly older than {a.max_age} days (a post older than that with a closing date still to come is missed)"
            break
        n += 1
    if not ordered:
        note("the list is NOT in date order: the age stop was switched off")
    rest = (stated - len(seen)) if stated is not None else None
    others = " · ".join(f"{s} {c.get('count')}" for s, c in sorted(cats.items()) if s not in (HOME, ABROAD) and c.get("count"))
    note(f"the site states {stated if stated is not None else 'no total'} post(s) in its two job categories "
         f"({HOME} {cats[HOME].get('count')}, {ABROAD} {cats.get(ABROAD, {}).get('count')}); {len(seen)} read on {min(n, last) - len(unread)} "
         f"page(s) of {last}, {rest if rest is not None else 'an unknown number'} not read; stopped at {stop}.")
    note(f"**emitted {emitted}** ({', '.join(f'{k} {v}' for k, v in sorted(by_country.items(), key=lambda x: -x[1])) or 'none'}) · set aside: "
         f"{closed} past their closing date ({before_posting} of the posts read state one earlier than their posting), {old} with no closing "
         f"date and older than {a.max_age} days (`--max-age`), " + ", ".join(f"{v} {k}" for k, v in why.items()) +
         f" · {held} over --limit · {missed} that do not read · {len(unread)} page(s) unread. Of the open posts {undated} state no closing "
         f"date and {late_open} are older than {a.max_age} days, open by their own date.")
    note(f"other categories, never requested, as the site counts them: {others or 'none'}.")
    if not emitted and not held:
        note("nothing is open on the pages read: the posts read well, so this zero is the board's state.")
    if unread or missed:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="JobsLinking (Uganda): job posts only; tenders and scholarships counted apart.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the two job categories, newest first, 100 posts a request")
    s_.add_argument("--full", action="store_true", help="read every page, not only those within --max-age")
    s_.add_argument("--max-pages", type=int, help="read at most this many pages (a sample)")
    s_.add_argument("--max-age", type=int, default=MAX_AGE,
                    help=f"a post with no closing date is emitted only at most this many days old (default {MAX_AGE})")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
