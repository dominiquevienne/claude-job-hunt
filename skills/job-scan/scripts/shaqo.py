#!/usr/bin/env python3
"""Shaqo (`www.shaqo.com`, Somalia / Somaliland) — the live list its home page renders on the server, read from one GET of «/».

  shaqo.py jobs [--limit N]

THE PAGE (#2551): `/` is a Nuxt + Apollo app rendered on the server. Its «Recent Jobs» block shows
one card per live job: title, employer, town, type, and a relative deadline. The Apollo cache it
ships (`window.__NUXT__ … ROOT_QUERY`) holds the query behind the block:
`job(limit: 30, order_by: created_at desc, where: {closing_date > now, status = APPROVED, type ≠ Tender})`.
It also holds each job's object, with its exact `closing_date` and `created_at`.
**Fewer rows than the limit means the block is the whole live list**: 22 rows under 30 on 2026-12-20.
As many rows as the limit means more may exist, and the run says so (exit 6). No GraphQL request is
sent: the page already carries the answer.

THE CACHE IS A FUNCTION: `window.__NUXT__=(function(a,b,…){return {…}}("id",!1,…))`. A value that
repeats is written as a parameter name (`closing_date:i`), and its literal sits in the argument list.
`nuxt_env()` maps the parameters to the arguments; `value()` reads a field as a literal or through that map.

THE RULES (2026-12-20): Cloudflare's managed `robots.txt`. `*` gets `Allow: /` with
`Content-Signal: search=yes, ai-train=no, use=reference`. ClaudeBot, anthropic-ai and Claude-Web are
refused; Claude-User is not named. A user's own job search is not training.
THE TRANSPORT: a 403 to our client on 2026-09-05; `/` answered 200 on 2026-12-20.
THE TERMS: `/terms`, read 2026-12-11 — `no-clause`.

THE RECORD: id = the job's uuid; url = `/job/<uuid>` (never opened); title; employer (from the
card); place (the site's `location`); type; `posted` and `closes` from the cache. `consultancy`,
`internship` and `training` flags come from `type`; tenders are already left out by the site's own
query. The country is read from the place only when it names one plainly. No description and no
contact are carried.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as htmllib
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

HOST = "www.shaqo.com"
BASE = f"https://{HOST}"
HOME = BASE + "/"

NUXT_RE = re.compile(r"window\.__NUXT__=\(function\(([^)]*)\)\{")
QUERY_RE = re.compile(r'"job\(\{\\"limit\\":(\d+),(?:[^"\\]|\\.)*\}\)":\[([^\]]*)\]')
ROW_RE = re.compile(r'id:"job:([0-9a-f-]{36})"')
OBJ_RE = re.compile(r'"job:([0-9a-f-]{36})":\{writable:true,enumerable:true,value:\{')
CARD_RE = re.compile(r'<h4 class="card-title[^"]*"><a href="/job/([0-9a-f-]{36})">(.*?)</a></h4>\s*<p class="card-sub">(.*?)</p>', re.S)
SPAN_RE = re.compile(r'<span class="mr-2">(.*?)</span>', re.S)

SOMALILAND = ("somaliland", "hargeisa", "berbera", "burao", "borama", "erigavo", "awdal")
PLACES = (("djibouti", "DJ"), ("kenya", "KE"), ("nairobi", "KE"), ("garissa", "KE"), ("ethiopia", "ET"),
          ("somalia", "SO"), ("mogadishu", "SO"), ("bosaso", "SO"), ("garowe", "SO"), ("kismayo", "SO"),
          ("baidoa", "SO"), ("galkayo", "SO"), ("dhusamareeb", "SO"), ("beledweyne", "SO"), ("barawe", "SO"))

EXIT_BROKEN, EXIT_PARTIAL = 2, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1398: what a `jobs` run must produce to count as working — the keys filled on every row of the
# run of 2026-12-20. **SCOPE: every live non-tender job, as long as the site's own query stays under its limit.**
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id", "closes", "employer"), "sweep": ("jobs",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[shaqo] {msg}", file=sys.stderr)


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
    if url != HOME:
        die(f"{url}: not the home page — this adapter asks for nothing else (no GraphQL, no job page)", EXIT_REFUSED)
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


def split_args(s):
    """Split a JavaScript argument list at its top-level commas."""
    out, cur, quote, esc, depth = [], [], None, False, 0
    for ch in s:
        if quote:
            cur.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            cur.append(ch)
        elif ch in "([{":
            depth += 1
            cur.append(ch)
        elif ch in ")]}":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def literal(s):
    s = s.strip()
    if s in ("void 0", "null"):
        return None
    if s in ("true", "!0"):
        return True
    if s in ("false", "!1"):
        return False
    if s.startswith('"'):
        try:
            return json.loads(s)
        except ValueError:
            return None
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return float(s) if "." in s else int(s)
    return None


def nuxt_env(body):
    """The `__NUXT__` function's parameters mapped to its arguments, and the function's body; or (None, None)."""
    m = NUXT_RE.search(body or "")
    if not m:
        return None, None
    end = body.find("</script>", m.end())
    src = body[m.end():end if end > 0 else len(body)]
    k, close = src.rfind("}("), src.rfind("))")
    if k < 0 or close < k:
        return None, None
    params = m.group(1).split(",")
    args = split_args(src[k + 2:close])
    if len(params) != len(args):
        return None, None
    return {p: literal(a) for p, a in zip(params, args)}, src[:k]


def objects(src):
    """Each `job:<uuid>` object's own text, cut before the next cache entry."""
    out = {}
    for m in OBJ_RE.finditer(src):
        rest = src[m.end():]
        n = re.search(r'\},"(?:job|company|ROOT_QUERY)', rest)
        out[m.group(1)] = rest[:n.start()] if n else rest[:4000]
    return out


def value(seg, key, env):
    m = re.search(r'(?:^|,)' + key + r':("(?:[^"\\]|\\.)*"|[A-Za-z_$][\w$]*)', seg or "")
    if not m:
        return None
    v = m.group(1)
    if v.startswith('"'):
        return literal(v)
    return env.get(v)


def cards(body):
    out = {}
    for m in CARD_RE.finditer(body or ""):
        spans = [htmllib.unescape(re.sub(r"<[^>]+>", "", s)).strip() for s in SPAN_RE.findall(m.group(3))]
        out[m.group(1)] = {"title": htmllib.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip(),
                           "employer": spans[0] if spans else None}
    return out


def country(place):
    p = (place or "").lower()
    if any(w in p for w in SOMALILAND):
        return "SOL"
    for word, cc in PLACES:
        if word in p:
            return cc
    return None


def day(s):
    return s[:10] if isinstance(s, str) and re.match(r"\d{4}-\d{2}-\d{2}", s) else None


def record(uuid, seg, card, env):
    title = value(seg, "title", env) or (card or {}).get("title")
    if not isinstance(title, str) or not title.strip():
        return None
    place = value(seg, "location", env)
    kind = value(seg, "type", env)
    kind = kind.strip() if isinstance(kind, str) else None
    low = (kind or "").lower()
    return {
        "source": "shaqo", "country": country(place) if isinstance(place, str) else None,
        "ledger_id": f"shaqo:{uuid}", "id": uuid, "url": f"{BASE}/job/{uuid}",
        "title": title.strip(), "employer": ((card or {}).get("employer") or None),
        "place": place.strip() if isinstance(place, str) else None,
        "type": kind,
        "posted": day(value(seg, "created_at", env)), "closes": day(value(seg, "closing_date", env)),
        "consultancy": low == "consultancy", "internship": low == "internship", "training": low == "training",
    }


def cmd_jobs(a, get=fetch):
    code, body = get(HOME)
    if code != 200:
        die(f"{HOME}: HTTP {code}")
    q = QUERY_RE.search(body or "")
    env, src = nuxt_env(body)
    if not q or env is None:
        die(f"{HOME}: no job query or no readable page data — the page changed shape.")
    limit, rows = int(q.group(1)), list(dict.fromkeys(ROW_RE.findall(q.group(2))))
    objs, shown = objects(src), cards(body)
    out, unread = [], 0
    for uuid in rows:
        r = record(uuid, objs.get(uuid), shown.get(uuid), env)
        if r is None:
            unread += 1
            continue
        out.append(r)
    for r in out[:a.limit] if a.limit else out:
        print(json.dumps(r, ensure_ascii=False))
    note(f"{len(out)} live job(s) emitted from the home page's own query ({len(rows)} row(s) under its limit of {limit})"
         + (f"; {a.limit} printed under --limit" if a.limit else "")
         + f"; {sum(r['consultancy'] for r in out)} consultancy(ies), {sum(r['internship'] or r['training'] for r in out)} internship/training;"
         " tenders are left out by the site's own query.")
    partial = []
    if rows and len(rows) >= limit:
        partial.append(f"the query returned {len(rows)} rows, as many as its limit of {limit} — more live jobs may exist")
    if unread:
        partial.append(f"{unread} row(s) with no readable title")
    if partial:
        note("PARTIAL: " + "; ".join(partial) + ".")
        sys.exit(EXIT_PARTIAL)
    note(f"under the limit ({len(rows)} < {limit}) — the whole live non-tender list.")


def main():
    p = argparse.ArgumentParser(description="Shaqo (Somalia / Somaliland): the live list the home page renders, read from one GET of «/» — no GraphQL, no job page.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s_ = sub.add_parser("jobs", help="every live non-tender job the home page carries")
    s_.add_argument("--limit", type=int)
    s_.set_defaults(fn=cmd_jobs)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
