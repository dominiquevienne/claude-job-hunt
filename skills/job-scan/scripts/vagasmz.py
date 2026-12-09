#!/usr/bin/env python3
"""Two Mozambican job boards on WordPress — emprego.co.mz (#1920) and Sovagas (#1921): the
adverts their own job sitemaps list, each read for the closing date it states.

  vagasmz.py jobs --host emprego|sovagas [--days 60] [--limit N]

WHY THE SITEMAPS: neither home page names a list endpoint (2026-12-09), and guessing one
would be guessing. Each `sitemap_index.xml` declares its job sitemaps (`job-sitemapN.xml`
on emprego.co.mz, back to 2013; `job_listing-sitemapN.xml` on Sovagas, back to 2023) — an
ARCHIVE of every advert, so the sitemaps are only a list of candidates:
- `--days` bounds what is read: the job sitemaps whose `lastmod` is inside the window, and
  in them the entries whose `lastmod` is inside it (60 days by default). An advert last
  modified before the window is not read, and the run says so.
- Each advert is opened, and its JobPosting decides: `validThrough` passed -> not emitted,
  counted as expired; no closing date at all -> emitted with `closes: None`, counted.

WHEN NEITHER EXISTS, THE TEXT: 5 of 99 Sovagas adverts had neither (2026-12-09), and the one
read wrote its deadline in the body — «Prazo para o envio das candidaturas: 27 de Outubro de
2026», expired. So a «prazo/até … D de <mês> de AAAA» in the text is read (`closes_in_text`),
the earliest one («Validade: 13 de Dezembro de 2026» on another). «no prazo de 30 dias» from a
publication is not a calendar date and is not computed; only an advert with no date anywhere is emitted with `closes: None`.

THE CLOSING DATE IS THE EARLIER OF TWO: the JobPosting's `validThrough` and the date the
page shows the candidate («Expira 26.12.2026» on emprego.co.mz, «Prazo dezembro 15, 2026»
on Sovagas). They agreed on emprego.co.mz; on Sovagas `validThrough` was a day EARLIER
than «Prazo» (2026-12-09). The earlier one is used so that no expired advert is emitted;
both are carried.

SOVAGAS'S RULES (2026-12-09) refuse by name GPTBot, ChatGPT-User, ClaudeBot, anthropic-ai,
Claude-Web, Google-Extended and PerplexityBot under «# Blocked AI Crawlers & Scrapers»; they
do not name Claude-User, and `*` is open (`_robots.allowed` open and certain). The owner's
ruling of 07.09.2026: a refusal naming ClaudeBot does not bind Claude-User. Its
`resume-sitemap.xml` (candidates' CVs) is never read.

No advert body is carried, so no contact is carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import datetime
import html as html_mod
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

# node -> (board, host, job-sitemap name pattern, country)
BOARDS = {
    "emprego": ("emprego-co-mz", "www.emprego.co.mz", r"job-sitemap\d*\.xml", "MZ"),
    "sovagas": ("sovagas", "sovagas.co.mz", r"job_listing-sitemap\d*\.xml", "MZ"),
}
ENTRY = re.compile(r"(?s)<(?:url|sitemap)>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?")
LDJSON = re.compile(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>')
EXPIRA = re.compile(r"Expira\s+(\d{1,2})\.(\d{1,2})\.(\d{4})")
PRAZO = re.compile(r"Prazo\s+([a-zç]+)\s+(\d{1,2}),\s*(\d{4})", re.I)
IN_TEXT = re.compile(r"(?:prazo|até|validade)\D{0,80}?(\d{1,2})\s+de\s+([a-zç]+)\s+de\s+(\d{4})", re.I)
MESES = {m: i for i, m in enumerate(("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
                                     "agosto", "setembro", "outubro", "novembro", "dezembro"), 1)}

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1920 / #1921: what a `jobs` run must produce to count as working — measured LIVE on
# 2026-12-09: title, url, ledger_id filled on every advert emitted.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(board, msg):
    print(f"[{board}] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


_PACES = {}


def fetch(url):
    gate(url)
    host = urllib.parse.urlsplit(url).netloc
    _PACES.setdefault(host, Pace(host, own=2.0)).wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA, "Accept": "text/html,application/xml;q=0.9", "Accept-Language": "pt-MZ,pt;q=0.9"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, type(e).__name__


def text(s):
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def label(v, key="name"):
    if isinstance(v, list):
        v = v[0] if v else None
    if isinstance(v, dict):
        v = v.get(key)
    return text(str(v)) if v not in (None, "") else None


def posting(page):
    for block in LDJSON.findall(page):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for x in (d if isinstance(d, list) else d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return None


def day(s):
    """The calendar date an ISO string states, in its own offset: '2026-12-14T23:59:59+02:00' -> '2026-12-14'."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s or "")
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None


def shown(page):
    """The closing date the page shows the candidate, or None."""
    t = text(page)
    m = EXPIRA.search(t)
    try:
        if m:
            return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
        m = PRAZO.search(t)
        if m and m.group(1).lower() in MESES:
            return datetime.date(int(m.group(3)), MESES[m.group(1).lower()], int(m.group(2))).isoformat()
    except ValueError:
        return None
    return None


def in_text(page):
    """A deadline written in the advert's own text («Prazo para o envio das candidaturas: 27 de
    Outubro de 2026»), read only when neither structured date exists — the earliest one written."""
    found = []
    for m in IN_TEXT.finditer(text(re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", page))):
        try:
            if m.group(2).lower() in MESES:
                found.append(datetime.date(int(m.group(3)), MESES[m.group(2).lower()], int(m.group(1))).isoformat())
        except ValueError:
            pass
    return min(found) if found else None


def record(board, country, url, page):
    p = posting(page)
    if not p or not label(p.get("title"), "name"):
        return None
    valid, on_page = day(label(p.get("validThrough"))), shown(page)
    dates = [d for d in (valid, on_page) if d]
    written = None if dates else in_text(page)
    dates = dates or ([written] if written else [])
    loc = p.get("jobLocation")
    loc = loc[0] if isinstance(loc, list) and loc else loc
    addr = loc.get("address") if isinstance(loc, dict) else None
    place = label(addr, "addressLocality") if isinstance(addr, dict) else label(addr)
    slug = urllib.parse.urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
    return {"source": board, "country": country, "ledger_id": f"{board}:{slug}", "id": slug, "url": url,
            "title": label(p.get("title")), "company": label(p.get("hiringOrganization")),
            "place": place, "posted": day(label(p.get("datePosted"))),
            "closes": min(dates) if dates else None, "valid_through_ldjson": valid, "closes_as_shown": on_page,
            "closes_in_text": written}


def cmd_jobs(a, get=fetch, today=None):
    board, host, pattern, country = BOARDS[a.host]
    today = today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    since = (datetime.date.fromisoformat(today) - datetime.timedelta(days=a.days)).isoformat()
    index = f"https://{host}/sitemap_index.xml"
    code, body = get(index)
    if code != 200:
        die(f"{index}: " + (f"HTTP {code}" if code else f"no answer ({body})"), EXIT_PARTIAL)
    maps = [(u, (lm or "")[:10]) for u, lm in ENTRY.findall(body)
            if re.search(r"/" + pattern + r"$", u) and (lm or "")[:10] >= since]
    if not maps:
        die(f"{index}: no job sitemap matching {pattern!r} modified since {since} — the index changed.", EXIT_PARTIAL)
    urls, failed = {}, []
    for m, _ in maps:
        c, b = get(m)
        if c != 200:
            failed.append(f"{m}: HTTP {c}")
            continue
        for u, lm in ENTRY.findall(b):
            if (lm or "")[:10] >= since and re.search(r"/vaga/[^/?#]+/?$", u):   # not the list root `/vaga/` (emprego.co.mz lists it)
                urls[u] = lm
    seen = emitted = expired = undated = 0
    bad = []
    for u in sorted(urls, key=lambda k: urls[k], reverse=True):
        if a.limit and emitted >= a.limit:
            break
        seen += 1
        c, page = get(u)
        if c != 200:
            bad.append(f"{u} (HTTP {c})")
            continue
        rec = record(board, country, u, page)
        if rec is None:
            bad.append(f"{u} (no JobPosting with a title)")
            continue
        if rec["closes"] is None:
            undated += 1
        elif rec["closes"] < today:
            expired += 1
            continue
        print(json.dumps(rec, ensure_ascii=False))
        emitted += 1
    note(board, f"{len(maps)} job sitemap(s) modified since {since}; {len(urls)} advert(s) modified in the window, "
                f"{seen} read: {emitted} emitted, {expired} past their closing date (not emitted), {undated} "
                f"without one (emitted), {len(bad)} unreadable" + (": " + "; ".join(bad[:5]) if bad else "") + (f"; {len(failed)} sitemap(s) failed: " + "; ".join(failed) if failed else "")
                + f". Adverts last modified before {since} are not read (--days).")
    if not emitted:
        sys.exit(EXIT_BROKEN)
    if failed or bad:
        sys.exit(EXIT_PARTIAL)


def main(argv=None):
    p = argparse.ArgumentParser(description="emprego.co.mz and Sovagas (Mozambique): the open adverts their job sitemaps list.")
    sub = p.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="the adverts modified in the window, none past its closing date")
    j.add_argument("--host", required=True, choices=sorted(BOARDS))
    j.add_argument("--days", type=int, default=60)
    j.add_argument("--limit", type=int)
    j.set_defaults(fn=cmd_jobs)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
