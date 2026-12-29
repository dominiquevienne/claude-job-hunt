"""Read a board through its advert sitemap and the `JobPosting` of each advert page.

Shared by `publicjobs_ch.py`, `zentraljob.py`, `sozjobs_ch.py`, `dealls.py`, `hiredly.py`, `makesense_jobs.py`, `medienjobs_ch.py`, `mantu.py` and `itewiki.py`;
`hospital_jobs_ch.py`, `journal_palaces.py`, `caducee.py`, `lebakonect.py`, `gojobs.py`, `gazette_mv.py`, `jobs4bw.py`, `gov_ls_jobs.py`, `nbn_jobboard.py`, `ijob_am.py`, `mkk_gov_kg.py`, `ncss_cn.py`, `karir_jakarta.py`, `ricebowl.py`, `apsjobs.py`, `careers_vic.py`, `smartjobs_qld.py`, `wa_jobs.py`, `tas_jobs.py`, `nt_jobs.py`, `gazette_nz.py`, `healthnz_jobs.py`, `csc_mn.py`, `province_sud_nc.py`, `collegenp.py`, `konkursi_rks.py`, `hse_ie.py`, `dim_az.py`, `gazette_lk.py`, `ubd_bn.py`, `azdarar_am.py`, `fpsc_pk.py` and `epam.py` use its reader and its rules on rows.

WHAT IT SETTLES ONCE FOR ALL OF THEM

- **A closed advert is never emitted**: a `validThrough` in the past, or a page that answers
  404 or 410. Without a closing date, an advert older than `max_age` days is set aside.
- **Contacts are read only to be declared.** The structured contact and the employer's
  e-mail never reach the row; their names do, when the page filled them.
- **The advert's text is not emitted**: it can name people. `description_chars` says it exists.
- **Every page costs the host a request**, so a run opens a bounded number of adverts and says
  how many it left closed.
"""
import datetime
import html as htmlmod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body, decompress_body
from _ldjson import label, one, postings
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
from _withheld import dropped_blocks, filled, is_date, taken, withheld_a_contact
import _gated  # #1607: redirects follow only where the rules allow the target
import _tls  # noqa: E402  (#2513: a host's own intermediate, when it forgot to send it)
import _withheld

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
MAX_AGE = 60

# The ONLY keys a row leaves with (#75: name what you emit, not what you drop).
KEEP = ("source", "country", "ledger_id", "id", "url", "title", "employer", "place", "postal_code", "region",
        "posted", "closes", "employment_type", "hours", "kind", "field", "start", "tags", "training",
        "salary_min", "salary_max", "salary_currency", "salary_unit", "description_chars",
        "withheld_fields", "contacts_withheld")

MAIL = re.compile(r"[\w.+-]+\s?@\s?[\w-]+(?:\.[\w-]+)+")
PHONE = _withheld.phone(r"\+?\(?\d[\d\s()./-]{7,}\d")

# An apprenticeship, an internship or a study place. «Ausbildungsverantwortliche» and «Koch EFZ»
# are jobs, so neither «Ausbildung» nor «EFZ» decides alone.
TRAINING = re.compile(r"(?i)\blehrstellen?\b|\blehre als\b|^(?:start|lehrbeginn|\W|\d)*lernende|\bausbildung\s+(?:zum|zur|als)\b"
                      r"|\bausbildungspl[aä]tz|\bpraktik(?:um|a)\b|\bpraktikums(?:stelle|platz)|\bpraktikant|\bvolontariat|\bvolont[äa]r"
                      r"|\btrainee\b|\bstudienpl[aä]tz|\bstagiaire\b|\bstages?\b|\balternan(?:ce|t)|\bapprenti|\binternships?\b|\binterns?\b|\bmagang\b")


def text(s):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def scrub(s):
    if not s:
        return s
    s = MAIL.sub("[e-mail withheld]", s)
    return PHONE.sub(lambda m: m.group() if is_date(m.group()) or len(re.findall(r"\d", m.group())) < 9
                     else "[telephone withheld]", s)


LATIN_PLAIN = str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ð": "d", "þ": "th", "æ": "ae", "œ": "oe", "ı": "i",
                             "ħ": "h", "ŧ": "t", "ŀ": "l"})


def fold(s):
    """«Pflegefachfrau Zürich» and an address's «pflegefachfrau-zuerich» meet here.

    **Letters and digits of every script are kept** (#2481): until 2026-12-19 everything outside
    `[a-z0-9]` was erased, so «집배원», «бухгалтер» or «محاسب» folded to nothing. Diacritics are
    still dropped, then the text is recomposed (NFC), so a Hangul syllable stays one syllable.
    """
    s = htmlmod.unescape(urllib.parse.unquote(s or "")).lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    # Latin letters NFD does not decompose: an address writes «lodz», «tromso», «dakovo».
    s = s.translate(LATIN_PLAIN)
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFC", s)).strip()


def empty_queries(queries):
    """The queries that keep no letter or digit once folded («-», «!!»): they would match nothing."""
    return [q for q in queries or () if not fold(q)]


def wanted(address, queries):
    """True when the address carries every word of one of the queries, or when none is given.

    A query that folds to nothing is an error, never a filter that rejects every advert in silence
    (#2481): `ValueError` names it. An adapter checks `empty_queries()` before its first request.
    """
    if not queries:
        return True
    bad = empty_queries(queries)
    if bad:
        raise ValueError(f"--query {bad[0]!r} keeps no letter or digit: it would match nothing")
    a = fold(address)
    return any(all(w in a for w in fold(q).split()) for q in queries)


def day(s):
    m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    try:
        return datetime.date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


COUNTRIES = {"france": "FR", "suisse": "CH", "monaco": "MC", "belgique": "BE", "luxembourg": "LU", "canada": "CA",
             "saint barthelemy": "BL", "polynesie francaise": "PF", "etats unis": "US", "senegal": "SN", "maroc": "MA",
             "espagne": "ES", "italie": "IT", "allemagne": "DE", "royaume uni": "GB", "portugal": "PT",
             "finland": "FI", "suomi": "FI"}


def country_code(name):
    """The ISO code of a country a French board writes out; as written when this short list lacks it."""
    return COUNTRIES.get(fold(name), (name or "").strip() or None)


def stated_country(name, default):
    """The advert's country: the board's own when none is stated, `None` when the name is not one we know."""
    if not (name or "").strip():
        return default
    name = name.strip()
    return name.upper() if re.fullmatch(r"[A-Za-z]{2}", name) else COUNTRIES.get(fold(name))


class Reader:
    """One host: the guard on every URL, its pace, its pages."""

    def __init__(self, source, host, own, lang="de-CH"):
        self.source, self.host, self.lang = source, host, lang
        self.pace = Pace(host, own=own)

    def note(self, msg):
        print(f"[{self.source}] {msg}", file=sys.stderr)

    def die(self, msg, code=EXIT_BROKEN):
        print(f"ERROR: {msg}", file=sys.stderr)
        sys.exit(code)

    def gate(self, url):
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "https" or parts.netloc != self.host:
            self.die(f"{url}: not {self.host} -- never sent", EXIT_REFUSED)
        a = robots_allowed(parts.netloc, full_path(parts), agents=("claude-user",))
        if a["allowed"] is None:
            self.die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
        if not a["allowed"]:
            self.die(f"{url}: {a['reason']}", EXIT_REFUSED)
        return a

    def get(self, url):
        """(HTTP code, text); a transport failure is code 0, so one bad page does not lose the run."""
        self.gate(url)
        self.pace.wait()
        req = urllib.request.Request(wire_url(url), headers={
            "User-Agent": UA, "Accept-Language": self.lang, "Accept-Encoding": "gzip"})
        try:
            # #2513: `None` (the default context) for every host but those `_tls.CHAINS` names.
            with _gated.urlopen(req, timeout=90, context=_tls.context_for(self.host)) as r:
                return r.getcode(), decode_body(decompress_body(r.read(), r.headers), r.headers)[0]
        except urllib.error.HTTPError as e:
            return e.code, ""
        except (urllib.error.URLError, OSError, EOFError) as e:
            self.note(f"{url}: {type(e).__name__}: {e}")
            return 0, ""


def finish(row):
    """Scrub what the advertiser typed, say what was withheld, keep the named keys only."""
    for k in ("title", "employer", "place", "kind", "field", "start", "hours"):
        row[k] = scrub(row.get(k)) or None
    row["training"] = bool(row.get("training")) or bool(TRAINING.search(row.get("title") or ""))
    row["withheld_fields"] = sorted(set(row.get("withheld_fields") or ()) | set(taken(row)))
    row["contacts_withheld"] = withheld_a_contact(row["withheld_fields"])
    return {k: row.get(k) for k in KEEP}


def posting(page):
    """The page's `JobPosting`, or `None`.

    An advertiser's text can hold a raw `<script>` tag: on sozjobs.ch, advert J1001867 on 2026-12-10.
    The block then stops inside its own description and no longer parses. We never emit that text, so
    it is emptied and the rest is read.
    """
    found = postings(page)
    if found:
        return found[0]
    m = re.search(r"application/ld\+json[^>]*>\s*(\{.*?\})\s*</script>", page, re.S)
    if not m:
        return None
    block = re.sub(r'"description":".*"(?=,"[A-Za-z@]+":|\}$)', '"description":""', m.group(1), flags=re.S)
    found = postings(f'<script type="application/ld+json">{block}</script>')
    return found[0] if found else None


def title_of(p):
    return text(label(p.get("title")) or "")


def facts(p, country):
    """What a `JobPosting` states besides its title; the adapter names the source, the ids and the address."""
    org = one(p.get("hiringOrganization"))
    addr = one(one(p.get("jobLocation")).get("address"))
    pay = one(p.get("baseSalary"))
    val = one(pay.get("value"))
    gone = list(dropped_blocks(p, ["applicationContact"]))
    gone += [f"hiringOrganization:{k}" for k in ("email", "telephone") if filled(org.get(k))]
    gone += ["jobLocation:street"] if filled(addr.get("streetAddress")) else []
    kinds = p.get("employmentType")
    posted, closes = day(p.get("datePosted")), day(p.get("validThrough"))
    return {
        "country": stated_country(label(addr.get("addressCountry")), country),
        "employer": text(label(org) or label(p.get("hiringOrganization")) or ""),
        "place": text(label(addr.get("addressLocality")) or ""),
        "postal_code": label(addr.get("postalCode")), "region": text(label(addr.get("addressRegion")) or "") or None,
        "posted": posted.isoformat() if posted else None, "closes": closes.isoformat() if closes else None,
        "employment_type": [kinds] if isinstance(kinds, str) else kinds or None,
        "hours": text(label(p.get("workHours")) or ""),
        "salary_min": val.get("minValue", val.get("value")), "salary_max": val.get("maxValue"),
        "salary_currency": label(pay.get("currency")), "salary_unit": label(val.get("unitText")),
        "description_chars": len(text(label(p.get("description")) or "")) or None,
        "training": bool(kinds and "INTERN" in (kinds if isinstance(kinds, list) else [kinds])),
        "withheld_fields": gone,
    }


def verdict(row, today, max_age=MAX_AGE):
    """`"closed"`, `"old"` or `None`. An advert that closes today is open."""
    closes, posted = day(row.get("closes")), day(row.get("posted"))
    if closes:
        return "closed" if closes < today else None
    return "old" if posted and (today - posted).days > max_age else None


def emit(row):
    print(json.dumps(finish(row), ensure_ascii=False))


def walk(reader, adverts, row_of, queries=(), max_ads=None, max_age=MAX_AGE, limit=None, get=None, today=None,
         ordered=False, closed_text=None):
    """Open the adverts `[(id, url)]`, newest id first unless they come `ordered`, and emit the open ones.

    `row_of(posting, id, url)` is the adapter's own row. `closed_text` is the sentence a page shows
    once its advert is closed and its `JobPosting` gone.
    """
    get, today = get or reader.get, today or datetime.date.today()
    if empty_queries(queries):
        reader.die(f"--query {empty_queries(queries)[0]!r} keeps no letter or digit: it would match nothing, "
                   f"so nothing is read (#2481).")
    match = [(i, u) for i, u in adverts if wanted(u, queries)]
    if not ordered:
        match.sort(key=lambda x: int(re.sub(r"\D", "", x[0]) or 0), reverse=True)
    todo = match[:max_ads] if max_ads else match
    n = dict.fromkeys(("opened", "gone", "closed", "old", "unread", "undated", "training", "emitted"), 0)
    unread = []
    for ident, url in todo:
        if limit and n["emitted"] >= limit:
            break
        n["opened"] += 1
        code, page = get(url)
        if code in (404, 410):
            n["gone"] += 1
            continue
        found = posting(page) if code == 200 else None
        if code == 200 and not found and closed_text and closed_text in text(page):
            n["closed"] += 1
            continue
        row = row_of(found, ident, url) if found else None
        if not row or not row["title"]:
            n["unread"] += 1
            unread.append(f"{url} (HTTP {code})")
            continue
        why = verdict(row, today, max_age)
        if why:
            n[why] += 1
            continue
        n["undated"] += not row["posted"]
        n["emitted"] += 1
        n["training"] += finish(dict(row))["training"]
        emit(row)
    reader.note(f"{len(adverts)} advert(s) in the sitemap"
                + (f", {len(match)} whose address carries the words asked for" if queries else "")
                + f"; {n['opened']} opened, {len(match) - n['opened']} NOT opened"
                + (" (the newest come first; `--max-ads` or `--full` opens more)" if len(match) > n["opened"] else "")
                + f"; set aside: {n['gone']} gone (404 or 410), {n['closed']} past their closing date{' or said closed by the page' if closed_text else ''}, {n['old']} without one "
                  f"and posted more than {max_age} days ago; {n['unread']} unread; **{n['emitted']} emitted**, "
                  f"{n['training']} of them apprenticeships or internships (`training`), {n['undated']} without a date.")
    if unread:
        reader.note("unread: " + "; ".join(unread[:5]) + (f" and {len(unread) - 5} more" if len(unread) > 5 else ""))
    if queries and not match:
        reader.note("no address carries these words: try fewer or shorter ones, in the board's language.")
    if n["unread"]:
        sys.exit(EXIT_PARTIAL if n["emitted"] else EXIT_BROKEN)


def options(s, default, note):
    """The options of the `list` command `s` of a board read through its sitemap."""
    s.add_argument("--query", action="append", default=[],
                   help="open only adverts whose address carries these words; may be repeated (one match is enough)")
    s.add_argument("--max-ads", type=int, default=default, help=f"adverts opened at most ({default}): {note}")
    s.add_argument("--full", action="store_true", help="open every advert")
    s.add_argument("--max-age", type=int, default=MAX_AGE,
                   help=f"without a closing date, an advert posted more than N days ago is set aside ({MAX_AGE})")
    s.add_argument("--limit", type=int, help="stop after N rows emitted")
    return s
