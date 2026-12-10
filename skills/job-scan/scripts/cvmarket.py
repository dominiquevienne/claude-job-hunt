#!/usr/bin/env python3
"""CV Market (`www.cvmarket.lt`, Lithuania; `www.cvmarket.lv`, Latvia, `--site lv`, #1851; CV Keskus, `www.cvkeskus.ee`,
Estonia, `--site ee`, #1852) — the list its server renders,
25 ads a page: a declared sample of N pages, the site's own order.

  cvmarket.py list [--pages N] [--limit N]

HELD since 2026-12-10 (#2273): article 2.10 of the terms forbids automatic queries and sets 10 000 euros for each one. Nothing is
sent, whatever `config.yml` says (`_refusal.py`). What follows describes the reading as it was.

THE RULES: `*` opens `/darbo-skelbimai` and its `?start=N`.

THE PAGE: each ad is an `<article data-component-jobId>`: title in its `h2`, employer in
`span.job-company`, place in `span.location`, pay in `div.salary-block`, a relative date («prieš 2
val.»). The tag's `data-event` analytics JSON is NOT read: its `item_id` and `item_name` belonged
to ANOTHER ad in 19 of 25 cards on 2026-12-08. The pager writes `?start=25` … `?start=<last>`. NO COUNT IS STATED: the
last `start` is a bound read from the pager, printed as such, never a denominator.

THE RECORD: id, link (the page's own href — never opened), title, employer, place, pay as written, and a date when the label is in minutes, hours or days (else the raw label).
Title and employer are scrubbed of e-mail addresses and telephone numbers.

Measured for #1850, 2026-12-08.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _withheld  # #1812: the shared ASCII bounds on a telephone number
from _withheld import is_date, withheld_a_contact

# #1851: one platform, two sites — the Latvian one has its own id sequence, so the ledger names the site
SITES = {
    "lt": {"host": "www.cvmarket.lt", "path": "/darbo-skelbimai", "country": "LT", "prefix": "cvmarket",
           "list_name": "Visi darbo skelbimai",
           "ago": r">\s*(prieš\s+(\d+)\s*(min|val|d)\.?)\s*<", "label": r">\s*(prieš\s+[^<]{1,20}?)\s*<",
           "units": {"min": "minutes", "val": "hours", "d": "days"}, "words": {},
           "utc": 2, "left": None},  # no «N days left» form observed in LT
    "lv": {"host": "www.cvmarket.lv", "path": "/darba-piedavajumi", "country": "LV", "prefix": "cvmarket-lv",
           "list_name": "Darba piedāvājumi",
           "ago": r">\s*(pirms\s+(\d+)\s*(minūt|stund|dien)\w*)\s*<", "label": r">\s*(pirms\s+[^<]{1,24}?)\s*<",
           "units": {"minūt": "minutes", "stund": "hours", "dien": "days"},
           "words": {"vakardien": 1},  # «yesterday», seen on 16 of 125 LV ads on 2026-12-08
           "utc": 2, "left": r">\s*atlikušas\s+(\d+)\s+dienas\s*<"},  # «3 days left», 2 of 125
    "ee": {"host": "www.cvkeskus.ee", "path": "/toopakkumised", "country": "EE", "prefix": "cvkeskus",  # #1852
           "list_name": "Tööpakkumised",
           "ago": r">\s*((\d+)\s*(minut|tund|päev)\w*\s+tagasi)\s*<", "label": r">\s*([^<>]{1,24}?\s+tagasi)\s*<",
           "units": {"minut": "minutes", "tund": "hours", "päev": "days"},
           "words": {"päev tagasi": 1},  # «a day ago», no number — 21 of 125 EE ads on 2026-12-08
           "utc": 2, "left": r">\s*(\d+)\s+päeva\s+jäänud\s*<"},  # «2 days left», 1 of 125
}


# #2273: one company, three sites, one article 2.10 — and a penalty for each query. Held: no line of the user opens it.
REFUSED = {"board": "cvmarket-lt", "host": "www.cvmarket.lt", "by": "terms", "clause": "article 2.10",
           "says": "Naudotojas įsipareigoja nenaudoti Internetinės svetainės per programinę įrangą ar prietaisus, "
                   "leidžiančius atlikti automatinius tyrimus be žmonių dalyvavimo. Pažeidus šią sąlygą, CV Keskus OU "
                   "filialas turi teisę reikalauti iš kiekvieno pažeidėjo sumokėti 10 000 eurų baudą už kiekvieną "
                   "pažeidimą. Kiekvienas šios nuostatos sąlygas pažeidžiantis tyrimas laikomas atskiru (individualiu) "
                   "pažeidimu.",
           "means": "the user may not use the site with software or devices that make automatic queries without a person; "
                    "for a breach the company may claim 10 000 euros from each offender for each violation, and every query "
                    "that breaks this rule counts as a separate violation",
           "note": "the same article 2.10, with the same penalty, stands on the three sites of this company, each in its "
                   "own language: https://www.cvmarket.lt/agreements.php, https://www.cvmarket.lv/agreements.php and "
                   "https://www.cvkeskus.ee/agreements.php",
           "boards": {"www.cvmarket.lt": "cvmarket-lt", "www.cvmarket.lv": "cvmarket-lv", "www.cvkeskus.ee": "cvkeskus"},
           "held": "the publisher sets a penalty for each violation, and what to do about it is a question put to the owner "
                   "(Q51)",
           "at": "https://www.cvmarket.lt/agreements.php", "read": "2026-12-10"}
# the sentence each site writes, so that a run quotes the one of the site it was asked for
IN_ITS_WORDS = {
    "www.cvmarket.lv": {"at": "https://www.cvmarket.lv/agreements.php",
                        "says": "Lietotājam nav atļauts izmantot Tīmekļa vietni ar tādu programmatūru vai ierīču palīdzību, kurās tiek "
                                "izmantoti automātiskie robotu vaicājumi. Ja Lietotājs neievēro šo noteikumu, CV Market ir tiesīgs "
                                "piedzīt no jebkura šī noteikumu pārkāpēja 10 000 eiro par katru pārkāpumu. Ikviens vaicājums, ar kuru "
                                "tiek pārkāpts šis noteikums, ir uzskatāms par atsevišķu (individuālu) pārkāpumu."},
    "www.cvkeskus.ee": {"at": "https://www.cvkeskus.ee/agreements.php",
                        "says": "Kasutajal on keelatud kasutada Veebikeskkonda tarkvara või vahendite abil, mis võimaldavad teha ilma "
                                "inimese sekkumiseta automaatseid päringuid. Käesoleva punkti rikkumisel on CV Keskusel õigus nõuda "
                                "igalt rikkujalt leppetrahvi 10 000 eurot iga rikkumise eest. Sealjuures loetakse eraldi rikkumiseks iga "
                                "päringut, mis rikub käesolevas punktis kokkulepitut."},
}


def use(site):
    """Bind the module to one site (`lt` by default, as imported)."""
    global SITE, HOST, BASE, LIST, AGO, LABEL, PAGER, _PACE
    SITE = SITES[site]
    HOST = SITE["host"]
    BASE = "https://" + HOST
    LIST = BASE + SITE["path"]
    AGO, LABEL = re.compile(SITE["ago"]), re.compile(SITE["label"])
    PAGER = re.compile(r'href="' + re.escape(SITE["path"]) + r'\?start=(\d+)"')
    _PACE = Pace(HOST, own=2.0)


PER_PAGE = 25
DEFAULT_PAGES = 5
RETRY_WAIT = 10
sleep = time.sleep
now = lambda: datetime.datetime.now(datetime.timezone.utc)  # noqa: E731

def eu_summer(utc):
    """The EU summer-time rule (since 1996): from the last Sunday of March to the last Sunday of
    October, 01:00 UTC both. Computed here because Windows ships no tz database (`ZoneInfo`
    fails at import there, #1869's Windows jobs)."""
    def last_sunday(month):
        d = datetime.datetime(utc.year, month, 31, 1, tzinfo=datetime.timezone.utc)
        return d - datetime.timedelta(days=(d.weekday() + 1) % 7)
    return last_sunday(3) <= utc.astimezone(datetime.timezone.utc) < last_sunday(10)

ARTICLE = re.compile(r"(<article\b[^>]*\bdata-component-jobId=\"(\d+)\"[^>]*>.*?</article>)", re.S)  # the tag carries data-event
HREF = re.compile(r'<a\s[^>]*?href="(/[^"?#]+-(\d+))"')
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# LT: eight national digits (fixed «5 XXX XXXX», mobile «6XX XXXXX») — the common body
PHONE_RE = _withheld.phone(r"\(?\+?\(?\d[\d\s()\-]{6,}\d")

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cvmarket] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    _refusal.stop(dict(REFUSED, **IN_ITS_WORDS.get(parts.netloc, {})), parts.netloc)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


use("lt")


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def scrub(s):
    """Contacts out of a field, and the names of what left (#1238/#1321)."""
    if not s:
        return s, []
    took = []
    if MAIL_RE.search(s):
        took.append("e-mail")
        s = MAIL_RE.sub("[e-mail withheld]", s)
    out = PHONE_RE.sub(lambda m: m.group(0) if is_date(m.group(0)) else "[telephone withheld]", s)
    if out != s:
        took.append("telephone")
    return out, took


def clean(s):
    return re.sub(r"\s+", " ", (s or "").replace("\xa0", " ")).strip() or None


def first(pattern, block):
    m = re.search(pattern, block, re.S)
    return clean(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))) if m else None


def record(jid, block):
    """One ad, from the card's VISIBLE markup. The `data-event` analytics JSON on the same tag is
    NOT used: on 2026-12-08 its `item_id` and `item_name` belonged to another ad in 19 of 25 cards."""
    h = HREF.search(block)
    if not h or h.group(2) != jid:
        return None
    title, t1 = scrub(first(r"<h2\b[^>]*>(.*?)</h2>", block))
    employer, t2 = scrub(first(r'<span\b[^>]*\bjob-company\b[^>]*>(.*?)</span>', block))
    text = html.unescape(block)
    r = {"source": "cvmarket", "country": SITE["country"], "ledger_id": f"{SITE['prefix']}:{jid}", "id": jid, "url": BASE + h.group(1),
         "title": title, "employer": employer, "place": first(r'<span\b[^>]*\bclass="location"[^>]*>(.*?)</span>', block),
         "pay": first(r'<div\b[^>]*\bsalary-block\b[^>]*>(.*?)</div>', block), "posted": None, "valid_through": None}
    # «N days left» is a deadline the board writes: valid_through = the country's date + N (only the
    # forms observed — LV «atlikušas N dienas», EE «N päeva jäänud»; a deadline, never a posting date)
    left = re.search(SITE["left"], text) if SITE["left"] else None
    if left:
        u = now().astimezone(datetime.timezone.utc)  # the country's date: EET, EEST under the EU rule
        local = (u + datetime.timedelta(hours=SITE["utc"] + eu_summer(u))).date()
        r["valid_through"] = (local + datetime.timedelta(days=int(left.group(1)))).isoformat()
    a = AGO.search(text)
    if a:
        n, unit = int(a.group(2)), a.group(3)
        delta = datetime.timedelta(**{SITE["units"][unit]: n})
        r["posted"] = (now() - delta).date().isoformat()
    elif any(re.search(rf">\s*{w}\s*<", text) for w in SITE["words"]):
        w = next(w for w in SITE["words"] if re.search(rf">\s*{w}\s*<", text))
        r["posted"] = (now() - datetime.timedelta(days=SITE["words"][w])).date().isoformat()
    else:
        lab = LABEL.search(text)
        if lab:
            r["posted_label"] = clean(lab.group(1))
    took = sorted(set(t1 + t2))
    if took:
        r["withheld_fields"] = took
        if withheld_a_contact(took):
            r["contacts_withheld"] = True
    return r


def cmd_list(a):
    want = max(1, a.pages)
    rows, last, failed, short, read, repeats, odd, n = {}, None, [], [], 0, 0, 0, 0
    page = 1
    while page <= want:
        url = LIST if page == 1 else f"{LIST}?start={PER_PAGE * (page - 1)}"
        code, body = get(url)
        found = ARTICLE.findall(body or "") if code == 200 else []
        if code == 200 and not found:
            sleep(RETRY_WAIT)
            code, body = get(url)
            found = ARTICLE.findall(body or "") if code == 200 else []
        if code != 200 or not found:
            if page == 1:
                die(f"{url}: HTTP {code}, {len(found)} ad(s) — the page changed shape or refused.")
            failed.append(f"page {page}: HTTP {code}, {len(found)} ad(s)")
            break
        n += 1
        starts = [int(x) for x in PAGER.findall(body)]
        last = max(starts + ([last] if last is not None else [])) if starts else last
        for block, jid in found:
            r = record(jid, block)
            if not r:
                odd += 1
                continue
            read += 1
            if r["id"] in rows:
                repeats += 1
            rows.setdefault(r["id"], r)
        if len(found) < PER_PAGE:
            short.append(f"page {page}: {len(found)}")
        if last is None or PER_PAGE * page > last:
            break
        page += 1
    out = list(rows.values())
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{n} page(s) of «{SITE['list_name']}» ({HOST}) read (the site's order): **{len(out)} distinct ad(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "")
         + f" — a SAMPLE: {PER_PAGE} × {n} = {PER_PAGE * n} expected on full pages; no count is stated"
         + (f" (the pager's last page starts at {last} — a bound, not a count)" if last is not None else "") + ".")
    if repeats:
        note(f"{read} row(s) read, **{repeats} repeated** from an earlier page — one row each.")
    if odd:
        note(f"**{odd} ad(s) whose link does not carry their own id** — not emitted.")
    if short:
        note("short page(s): " + "; ".join(short) + ".")
    if failed:
        note(f"**{len(failed)} page(s) failed** — " + "; ".join(failed) + f"; the {len(out)} read are printed.")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="CV Market (Lithuania) — a declared sample of the list its server renders; no ad page, no description.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the first N pages of «Visi darbo skelbimai»")
    s_.add_argument("--site", choices=sorted(SITES), default="lt", help="cvmarket.lt (default), cvmarket.lv (#1851) or cvkeskus.ee (#1852)")
    s_.add_argument("--pages", type=int, default=DEFAULT_PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    use(a.site)
    a.fn(a)


if __name__ == "__main__":
    main()
