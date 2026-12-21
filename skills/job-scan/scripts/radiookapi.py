#!/usr/bin/env python3
"""Radio Okapi (`www.radiookapi.net`, DR Congo): the «Offres d'emploi» section of the radio of the UN mission in the
DR Congo. Its list, the pages the list links, and each notice's body, read over HTTP. Issue #2647.

  radiookapi.py list [--pages N] [--limit N]

THE RULES: `robots.txt` (2026-12-21) is Drupal's default: one `*` group refusing only Drupal's own paths, and
**`Crawl-delay: 10`**, which `Pace` reads from the rules and applies between requests. The request goes out under
Claude-User.

THE TERMS: none found (2026-12-21). The root links no terms of use; the only rules text it links,
`/page/charte-de-bonne-conduite`, governs readers' comments. The record keeps the title, the date, the address and
the sort below, never the text of a notice.

THE LIST MIXES KINDS AND THE SITE DOES NOT SAY WHICH IS WHICH. Job ads, contract awards and calls for tender share
one content type (`node-type-offre-d-emploi`) and one field (`body`): nothing structural tells them apart. **So the
sort is a READING OF THE TEXT the notice writes, not a field the site writes** (pilot's decision on #2647). Two
closed lists of phrases, taken from real notices read on 2026-12-21, are searched in the BODY (never the title
alone), accents and case folded:

  SET_ASIDE  «attribution du contrat/marché», «appel(s) d'offre(s)», «invitation à soumissionner», «manifestation
             d'intérêt», «avis de marché», «demande de cotation/prix/proposition(s)»
  KEEP       «avis de recrutement», «offre(s) d'emploi», «appel à candidature(s)», «vacance de poste», «nous
             cherchons», «recrute», «titre du poste», «lieu d'affectation»

Only KEEP → emitted, `kind: "job"`. Only SET_ASIDE → set aside and counted, not emitted. NEITHER or BOTH → emitted
with `kind: "undetermined"` and counted, so a notice is never silently lost nor silently passed off as a job. The run
states the three counts against the notices read. On 20 notices read on 2026-12-21 (two list pages): 6 job, 9 set
aside (3 awards, 6 calls for tender), 2 undetermined (a survey, a news article), 3 unread (HTTP 502 and timeouts).

THE ROUTE: `/offre-demploi` writes ten notices a page (a title linking `/offre-demploi/<slug>`, a date
«18/12/2026 - 13:43») and its pager as `/offres-demploi/page/135?page=N` (351 on 2026-12-21: the archive goes back
years). The next page read is the lowest-numbered page the pages already read have linked, up to `--pages` (default
1); no address is composed. Each notice page is read for its body. A list page with other than ten notices before
the last page, a notice page that is not 200 or has no body, or a run with nothing read, exits 6.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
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
from _ua import TOKEN, ua_for
import _gated  # #1607: redirects follow only where the rules allow the target

HOST = "www.radiookapi.net"
BASE = f"https://{HOST}"
LIST = "/offre-demploi"
PER_PAGE = 10
EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8
CARD_RE = re.compile(r'(?s)<h2 class="field-content"><a href="(/offre-demploi/([a-z0-9-]+))">(.*?)</a></h2>'
                     r'.*?views-field-created">\s*<span class="field-content">([^<]*)</span>')
PAGE_RE = re.compile(r'href="(/offres-demploi/page/135\?page=(\d+))"')
BODY_RE = re.compile(r'(?s)property="content:encoded">(.*?)</article>')
DATE_RE = re.compile(r"(\d{2})/(\d{2})/(\d{4})\s*-\s*(\d{2}):(\d{2})")
SET_ASIDE = (r"attribution du (?:contrat|marche)", r"appels? d'offres?", r"invitation a soumissionner",
             r"manifestations? d'interet", r"avis de marche", r"demande de (?:cotation|prix|propositions?)")
KEEP = (r"avis de recrutement", r"offres? d'emploi", r"appel a candidatures?", r"vacance de poste",
        r"nous cherchons", r"\brecrute\b", r"titre du poste", r"lieu d'affectation")
RUN_CONTRACT = {"fields": ("title", "ledger_id", "url"), "sweep": ("list",)}
_PACE = []


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[radiookapi] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


def request(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.netloc != HOST:
        die(f"{url}: not {HOST} — never sent", EXIT_REFUSED)
    path = parts.path + (f"?{parts.query}" if parts.query else "")
    if not (path == LIST or re.fullmatch(r"/offres-demploi/page/135\?page=\d+", path)
            or re.fullmatch(r"/offre-demploi/[a-z0-9-]+", path)):
        die(f"{url}: only the list, the pages it links and its notices are read — never sent", EXIT_REFUSED)
    gate(url)
    if not _PACE:
        _PACE.append(Pace(HOST, own=2.0))   # the host's Crawl-delay (10 s) wins over our 2 s
    _PACE[0].wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": ua_for(TOKEN), "Accept": "text/html,*/*;q=0.8"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, f"{type(e).__name__}: {e}"


def text(fragment):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def fold(s):
    """Lower case, accents dropped, typographic apostrophes made plain, spaces collapsed."""
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("ʼ", "'"))


def kind_of(body_text):
    """`(kind, set_aside_hits, keep_hits)` — `job`, `set-aside` or `undetermined`, from the BODY's own words."""
    b = fold(body_text)
    a = [p for p in SET_ASIDE if re.search(p, b)]
    k = [p for p in KEEP if re.search(p, b)]
    if k and not a:
        return "job", a, k
    if a and not k:
        return "set-aside", a, k
    return "undetermined", a, k


def cards(page):
    """`[(path, slug, title, date)]` from one list page."""
    out = []
    for path, slug, title, when in CARD_RE.findall(page):
        m = DATE_RE.search(when)
        date = f"{m.group(3)}-{m.group(2)}-{m.group(1)}T{m.group(4)}:{m.group(5)}" if m else None
        out.append((path, slug, text(title), date))
    return out


def pager(page):
    """`{n: path}` of the pages this list page links."""
    return {int(n): p for p, n in PAGE_RE.findall(page)}


def cmd_list(a):
    code, page = request(BASE + LIST)
    if code != 200:
        die(f"{BASE}{LIST}: HTTP {code}", EXIT_PARTIAL)
    pages, nums, read_n, linked, last = [page], [0], {0}, pager(page), None
    while len(pages) < a.pages:
        todo = sorted(n for n in linked if n not in read_n)
        if not todo:
            break
        n = todo[0]
        code, nxt = request(BASE + linked[n])
        read_n.add(n)
        if code != 200:
            note(f"{BASE}{linked[n]}: HTTP {code} — the pages after it are not read")
            last = "broken"
            break
        pages.append(nxt)
        nums.append(n)
        linked.update(pager(nxt))
    top = max(linked) if linked else 0
    seen, rows, short = set(), [], []
    for i, p in enumerate(pages):
        cs = cards(p)
        if len(cs) != PER_PAGE and nums[i] != top:
            short.append(f"page {nums[i]}: {len(cs)} notices")
        for c in cs:
            if c[1] not in seen:
                seen.add(c[1])
                rows.append(c)
    if not rows:
        die(f"{BASE}{LIST}: no notice read — the shape moved, or the list is empty; this run cannot tell which",
            EXIT_PARTIAL)
    todo = rows[:a.limit] if a.limit else rows
    counts, bad, aside = {"job": 0, "set-aside": 0, "undetermined": 0}, [], []
    for path, slug, title, date in todo:
        code, body = request(BASE + path)
        b = BODY_RE.search(body or "") if code == 200 else None
        if not b or not text(b.group(1)):
            bad.append(f"{path} ({'HTTP ' + str(code) if code != 200 else 'no body'})")
            continue
        kind, hits_a, hits_k = kind_of(text(b.group(1)))
        counts[kind] += 1
        if kind == "set-aside":
            aside.append(slug)
            continue
        print(json.dumps({
            "source": "radiookapi", "country": "CD", "ledger_id": f"radiookapi:{slug}", "id": slug,
            "title": title, "posted": date, "kind": kind, "url": BASE + path,
        }, ensure_ascii=False))
    read = sum(counts.values())
    note(f"{len(pages)} list page(s) read of the {top + 1} linked; {len(rows)} distinct notice(s), {len(todo)} opened"
         + (f" under --limit {a.limit}" if a.limit else "") + f"; of the {read} read: **{counts['job']} job, "
         f"{counts['set-aside']} set aside, {counts['undetermined']} undetermined** (emitted with kind "
         f"`undetermined`); {len(bad)} unread. The sort is a reading of each notice's text, not a field the site writes.")
    if aside:
        note("set aside: " + ", ".join(aside))
    if short or bad or last:
        for s in short:
            note(f"short {s} (ten expected before the last page)")
        if bad:
            note("unread: " + "; ".join(bad))
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Radio Okapi (DR Congo): the «Offres d'emploi» list, sorted on each "
                                            "notice's own words into job, set-aside and undetermined.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="the list and the pages it links; one record per job or undetermined notice")
    s.add_argument("--pages", type=int, default=1, help="list pages to read (default 1; 351 linked on 2026-12-21, "
                                                        "10 s apart)")
    s.add_argument("--limit", type=int, help="notices to open at most")
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        die("--pages must be at least 1")
    a.fn(a)


if __name__ == "__main__":
    main()
