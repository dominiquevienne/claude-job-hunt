#!/usr/bin/env python3
"""Russia, «Вакансии для хороших людей» (`vdhl.ru`) — media, design, marketing and creative vacancies in Moscow and
Saint Petersburg, read on the site's home page and its pages `/page/N` (#2798).

  vdhl.py list [--pages 5] [--limit N]

THE ROUTE, AND WHY ONLY IT: the rules (`User-agent: *`, 2026-12-23) refuse `/category/`, `/tag/`, `/archive/`, every
query string and the feeds — the standard WordPress SEO set, given identically to Yandex, which reads as duplicate
control rather than «no listings» (the pilot's reading of 23.12, written on #2798 and on the card so the owner can
overturn it). The home page and `/page/N` are not refused, and they ARE the board's list: this script asks for those
and nothing else — its address guard refuses any other path before sending.

THE LIST: ~10 posts a page, newest first; each `<article class="… category-vacancy …">` is a vacancy (other categories —
articles about job hunting — are skipped). The run follows `<link rel="next">` to `/page/N+1` only, up to `--pages`
(default 5: the archive runs to some 470 pages and goes back to 2014; the bound is said).

THE RECORD: id (`post-<n>`), address (never opened), the post's heading (often generic: «работа в нко»), the
position — the first paragraph, which names it («Финансовый менеджер в благотворительный фонд …») — the day, the
salary as written, and `freelance` when the post is in that category. The rest of the excerpt is not kept.

THE SITE STATES NO COUNT: a run says what it read, and cannot be held against a total.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmlmod
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body
import _gated  # #1607: redirects follow only where the rules allow the target
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA

HOST = "vdhl.ru"
ROOT = f"https://{HOST}/"
MAX_PAGES = 5

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `list` run must produce to count as working — keys filled on every row of the run of 2026-12-23.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "posted"), "sweep": ("list",)}

_PACE = Pace(HOST, own=2.0)


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[vdhl] {msg}", file=sys.stderr)


def page_url(n):
    return ROOT if n == 1 else f"{ROOT}page/{n}"


def is_list(url):
    """The home page or one of its pages — nothing else is ever asked."""
    return url == ROOT or re.fullmatch(re.escape(ROOT) + r"page/[1-9]\d{0,3}", url or "") is not None


def fetch(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    if not is_list(url):
        die(f"{url}: not the home page of {HOST} or one of its pages — never sent", EXIT_REFUSED)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def text(markup):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip() or None


def day_of(s):
    m = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def posts(body):
    """`(articles seen, [(id or None, record or None)])` — vacancies only, in page order."""
    arts = re.findall(r'<article\b[^>]*\bclass="([^"]*)"[^>]*>(.*?)</article>', body or "", re.S)
    out = []
    for cls, blk in arts:
        classes = cls.split()
        if "category-vacancy" not in classes:
            continue
        pid = re.search(r"\bpost-(\d{1,9})\b", cls)
        link = re.search(r'<h1 class="entry-title"><a href="(https://vdhl\.ru/[a-z0-9-]{1,200})" rel="bookmark">(.*?)</a>', blk, re.S)
        day = day_of(text((re.search(r'<span class="date">(.*?)</span>', blk, re.S) or [0, ""])[1]))
        content = re.search(r'<div class="entry-content">(.*?)</div>', blk, re.S)
        first = re.search(r"<p>(.*?)</p>", content.group(1), re.S) if content else None
        position = text(first.group(1)) if first else None
        heading = text(link.group(2)) if link else None
        if not (pid and link and day and (position or heading)):
            out.append((pid.group(1) if pid else None, None))
            continue
        pay = text((re.search(r'<span class="salary">(.*?)</span>', blk, re.S) or [0, ""])[1])
        out.append((pid.group(1), {
            "source": "vdhl", "ledger_id": f"vdhl:{pid.group(1)}", "id": pid.group(1), "url": link.group(1),
            "title": position or heading, "heading": heading, "posted": day, "salary": pay,
            "freelance": "category-freelance" in classes, "country": "RU",
        }))
    return len(arts), out


def next_page(body, n):
    want = page_url(n + 1)
    for h in re.findall(r'<link rel="next" href="([^"]+)"', body or ""):
        if h.rstrip("/") == want.rstrip("/"):
            return want
    return None


def cmd_list(a, get=fetch):
    url, n, out, seen, broken, ended = ROOT, 0, [], set(), 0, False
    while url and n < a.pages:
        n += 1
        code, body = get(url)
        if code != 200:
            die(f"{url}: HTTP {code}")
        seen_arts, got = posts(body)
        if not seen_arts:
            die(f"{url}: HTTP 200 and no post on the page — the markup changed, or a challenge was served.")
        for ident, r in got:
            if ident is not None and ident in seen:
                continue
            if ident is not None:
                seen.add(ident)
            if r is None:
                broken += 1
            else:
                out.append(r)
        url = next_page(body, n)
        ended = url is None
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} vacancy(ies) read on {n} page(s); the site states no count"
         + (f" ({a.limit} printed under --limit)" if a.limit else "") + ".")
    if not ended:
        note(f"stopped at the --pages bound ({a.pages}); older posts are on later pages.")
    if broken:
        note(f"{broken} vacancy post(s) did not read (no id, address, day or title).")
        sys.exit(EXIT_PARTIAL)


def main():
    p = argparse.ArgumentParser(description="Russia, vdhl.ru: the newest vacancy posts on the home page and its pages.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("list", help="the vacancy posts of the newest --pages pages")
    s_.add_argument("--pages", type=int, default=MAX_PAGES)
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_list)
    a = p.parse_args()
    if a.pages < 1:
        die("--pages: 1 or more.", EXIT_REFUSED)
    a.fn(a)


if __name__ == "__main__":
    main()
