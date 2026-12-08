#!/usr/bin/env python3
"""HZZ — Burza rada (`burzarada.hzz.hr`) — Croatia's public employment service, its job exchange read on its own search, page after page, against the count it states.

  hzz_burzarada.py list [--max-pages N] [--limit N]   (--max-pages counts every page read, 2000 by default)

A COOKIE PROBE, THEN AN ASP.NET FORM — AND A SEARCH CAPPED AT 300

Every path first answers 302 towards `?AspxAutoDetectCookieSupport=1`: ASP.NET's
cookieless-session detection, which sets a cookie and waits for it back. It is
neither a challenge nor a refusal (#1444): a client that keeps its cookies gets
the page. The landing page states «Aktivnih oglasa 6001» (2026-12-08 00:45 UTC).
**Its search shows only the 300 newest** — an empty term gave 12 pages of 25,
the pager stopping at 12, and 4 pages of 75 once the page size was raised: 232
distinct out of 300 rows, the default sort by date overlapping its pages. So the
walk goes by the landing page's own **occupation tree**: 20 categories, each a
WebForms postback stating its own «Pronađeno oglasa» (IT: 63), and 246 groups
under them (one: 3). A category within the cap is read whole; one above it is
read group by group; a group still above it is read to the cap, and said. Every
list has its page size raised to 75 by its own selector, then its pager
(«Idi na stranicu N») is followed — each step the postback its link names,
posted with the page's own form fields, as a browser would. No `robots.txt`
(404: no rules, certain). Two seconds between requests.

THE WITNESS: «Aktivnih oglasa» against the distinct postings read; the lists above
the cap are named.

THE RECORD, FROM THE ROW (`div.prInfobox`): the posting code (`WebSifra`),
title, address (`RadnoMjesto_Ispis.aspx?WebSifra=<n>`), place of work, number
of workers sought, employer, application deadline («17.12.2026.» → ISO). No
contact is on the row; the posting page is not fetched. Requests go through
`_gated` (#1607).

Measured for #1444 (opened under #1372), 2026-12-08 00:40–01:00 UTC.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "burzarada.hzz.hr"
BASE = "https://burzarada.hzz.hr"
LIST = BASE + "/Posloprimac_RadnaMjesta.aspx"
POSTING = BASE + "/RadnoMjesto_Ispis.aspx?WebSifra={n}"
MAX_PAGES = 2000

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — the keys filled on the rows of the
# run of 2026-12-08.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "employer", "place"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[hzz_burzarada] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACE = Pace(HOST, own=2.0)
_OPENER = _gated.gated_opener(None, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def get(url, form=None):
    """GET, or POST the form fields given; returns (code, final url, body)."""
    gate(url)
    _PACE.wait()
    headers = {"User-Agent": UA, "Accept": "text/html", "Accept-Language": "hr,en;q=0.5"}
    data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        with _OPENER.open(urllib.request.Request(wire_url(url), data=data, headers=headers), timeout=90) as r:
            return r.getcode(), r.geturl(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or "")).replace("\xa0", " ")).strip() or None


def form_fields(body):
    """The page's own form fields, as a browser posts them: hidden and text inputs, checked boxes, selected options."""
    f = re.search(r'<form[^>]*id="aspnetForm"[^>]*>(.*)</form>', body or "", re.S)
    inner = f.group(1) if f else (body or "")
    out = []
    for tag in re.findall(r"<input\b[^>]*>", inner):
        a = {k.lower(): htmlmod.unescape(v) for k, v in re.findall(r'(\w+)="([^"]*)"', tag)}
        kind, name = a.get("type", "text").lower(), a.get("name")
        if not name or kind in ("submit", "button", "image", "reset", "file"):
            continue
        if kind in ("checkbox", "radio") and "checked" not in tag.lower():
            continue
        out.append((name, a.get("value", "on" if kind in ("checkbox", "radio") else "")))
    for name, opts in re.findall(r'<select\b[^>]*name="([^"]+)"[^>]*>(.*?)</select>', inner, re.S):
        values = re.findall(r"<option\b([^>]*)value=\"([^\"]*)\"", opts)
        chosen = [v for attrs, v in values if "selected" in attrs]
        if values:
            out.append((htmlmod.unescape(name), htmlmod.unescape(chosen[0] if chosen else values[0][1])))
    return out


def stated(body):
    m = re.search(r"Pronađeno oglasa:\s*(\d+)", text(body) or "")
    return int(m.group(1)) if m else None


def next_target(body, page):
    m = re.search(r'title="Idi na stranicu %d" href="javascript:__doPostBack\(&#39;([^&]+)&#39;' % (page + 1), body or "")
    return m.group(1) if m else None


def label(block, name):
    m = re.search(r'id="ctl00_MainContent_gwSearch_ctl\d+_%s"[^>]*>(.*?)</span>' % name, block, re.S)
    return text(m.group(1)) if m else None


def rows_of(body):
    grid = (body or "").split('id="ctl00_MainContent_gwSearch"', 1)
    if len(grid) < 2:
        return []
    grid = grid[1].split('<ul class="pagination">', 1)[0]
    out = []
    for block in grid.split('class="prInfobox"')[1:]:
        m = re.search(r"href='RadnoMjesto_Ispis\.aspx\?WebSifra=(\d+)'[^>]*>(.*?)</a>", block, re.S)
        if not m:
            continue
        n = m.group(1)
        deadline = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})\.?", label(block, "RadMjeRokPrijaveLabel") or "")
        sought = label(block, "StvarnoTrazenoRadnikaLabel")
        out.append({
            "source": "hzz_burzarada", "country": "HR", "ledger_id": f"hzz_burzarada:{n}", "id": n,
            "url": POSTING.format(n=n),
            "title": text(m.group(2)),
            "place": label(block, "MjeNazivLabel"),
            "workers_sought": int(sought) if sought and sought.isdigit() else None,
            "employer": label(block, "PosNazivLabel"),
            "deadline": f"{deadline.group(3)}-{int(deadline.group(2)):02d}-{int(deadline.group(1)):02d}" if deadline else None,
        })
    return out


CAP = 300  # the exchange's search shows its 300 newest postings, whatever the page size (12 × 25, 4 × 75)
CAT_RE = re.compile(r"__doPostBack\(&#39;(ctl00\$MainContent\$DataList1\$(ctl\d+)\$lnkKategorija)&#39;[^>]*>([^<]*)<")
GRP_RE = re.compile(r"__doPostBack\(&#39;(ctl00\$MainContent\$DataList1\$(ctl\d+)\$Skupine\$rptSkupine\$ctl\d+\$lnkSkupina)&#39;[^>]*>([^<]*)<")


def postback(body, url, target, extra=()):
    form = [(k, v) for k, v in form_fields(body) if k not in ("__EVENTTARGET", "__EVENTARGUMENT") and k not in dict(extra)]
    code, url2, body2 = get(url, form + list(extra) + [("__EVENTTARGET", target), ("__EVENTARGUMENT", "")])
    if code != 200:
        die(f"{url}: HTTP {code} on the postback {target}", EXIT_PARTIAL)
    return url2, body2


class Walk:
    def __init__(self, max_pages):
        self.rows, self.seen, self.pages, self.max_pages = [], set(), 0, max_pages
        self.capped, self.walked = [], []

    def take(self, body):
        for r in rows_of(body):
            if r["id"] not in self.seen:
                self.seen.add(r["id"])
                self.rows.append(r)

    def results(self, url, body, name):
        """One result list (a category or a group): page size raised to 75 by its own selector, then its pager."""
        n = stated(body) or 0
        if n > 10 and 'name="ctl00$MainContent$ddlPageSize"' in body:
            url, body = postback(body, url, "ctl00$MainContent$ddlPageSize", (("ctl00$MainContent$ddlPageSize", "75"),))
        page = 1
        while True:
            self.take(body)
            self.pages += 1
            if self.pages >= self.max_pages:
                break
            target = next_target(body, page)
            if not target:
                break
            url, body = postback(body, url, target)
            page += 1
        self.walked.append((name, n))
        if n > CAP:
            self.capped.append((name, n))


def cmd_list(a):
    code, url, land = get(LIST)  # the cookie probe's 302 sets the cookie; the landing page carries the category tree
    if code != 200:
        die(f"{LIST}: HTTP {code}")
    cats = CAT_RE.findall(land)
    groups = GRP_RE.findall(land)
    if not cats:
        die(f"{LIST}: HTTP 200 and no category of the occupation tree — the page changed shape.", EXIT_PARTIAL)
    m = re.search(r"Aktivnih oglasa\s*(\d+)", text(land) or "")
    total = int(m.group(1)) if m else None
    w = Walk(a.max_pages)
    for target, slot, name in cats:
        if w.pages >= a.max_pages:
            break
        url2, body = postback(land, url, target)
        n = stated(body) or 0
        if n <= CAP:
            w.results(url2, body, text(name))
            continue
        for gtarget, gslot, gname in groups:
            if gslot != slot or w.pages >= a.max_pages:
                continue
            url3, gbody = postback(land, url, gtarget)
            w.results(url3, gbody, f"{text(name)} › {text(gname)}")
    for r in w.rows[:a.limit] if a.limit else w.rows:
        print(json.dumps(r, ensure_ascii=False))
    note(f"the job exchange by its own occupation tree ({len(cats)} categories, a category above {CAP} walked by its groups): "
         f"{len(w.walked)} list(s), {w.pages} page(s); **{len(w.rows)} distinct posting(s) emitted**"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if w.capped:
        note("above the search's cap of %d, read to it: " % CAP + ", ".join(f"«{n}» {c}" for n, c in w.capped) + ".")
    if w.pages >= a.max_pages:
        note(f"stopped at --max-pages {a.max_pages}; more lies beyond.")
    if total is None:
        note("no «Aktivnih oglasa» on the landing page — nothing to compare.")
    else:
        gap = total - len(w.rows)
        note(f"{len(w.rows)} read, «Aktivnih oglasa {total}» — " + ("equal." if gap == 0 else
             f"{abs(gap)} " + ("short" if gap > 0 else "more") + "; a posting may sit in several groups or none, and the exchange moves while it is walked."))


def main():
    p = argparse.ArgumentParser(description="HZZ Burza rada — its own search with an empty term, page after page through its own pager postbacks, against «Pronađeno oglasa».")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="every posting of the job exchange")
    s.add_argument("--max-pages", type=int, default=MAX_PAGES)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_list)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
