#!/usr/bin/env python3
"""Fetch ads from the StepStone platform — eleven domains, six inventories, one
result list that pads itself with ads that do not match.

One application serves Totaljobs, Jobsite, Caterer, CWJobs, IrishJobs, NIJobs,
Jobs.ie and StepStone DE/AT/BE/NL. They run **the same bundle** (`client-bundle.js`,
v4.107.0 on 2026-09-02), the same design system (`data-genesis-element`), the
same card contract (`data-at="job-item"`) and the same ad markup, and they are
told apart by one number — `siteId`, in `window.__PRELOADED_STATE__.header`.

  GET /jobs/<keyword>                     → the result list, 25 cards, HTTP 200
  GET /jobs/<keyword>/in-<place>          → the same, narrowed by location
  GET /jobs/<keyword>?page=<n>            → page n, where the site allows it
  GET /job/x/y-job<id>                    → the ad (UK/IE), slug ignored
  GET /stellenangebote--x--<id>-inline.html → the ad (StepStone), slug ignored

**No browser, no account, no key** — but two constraints that decide the code.

THE COUNT ON THE PAGE IS NOT THE COUNT OF ADS THAT MATCH. Every result list
carries an analytics payload, `data-atx-onpageview-payload`, and it breaks its
own total down:

    stepstone.nl  "software developer"  total:26   main:1    semantic:25
    stepstone.be  "software developer"  total:607  main:110  semantic:497
    stepstone.at  "softwareentwickler"  total:519  main:248  semantic:271
    stepstone.de  "softwareentwickler"  total:4962 main:4892 semantic:70
    totaljobs     "software developer"  total:3786 main:3785 semantic:1
    irishjobs     "software developer"  total:408  main:408  semantic:0

**`semantic` is the platform's own word for ads it decided were related.** On
stepstone.nl, 25 of the 26 results for "software developer" are that — the
board holds **one** literal match and serves a full page of 25 cards anyway.
Nothing in the visible list separates the two populations, and the payload
gives counts, not per-card attribution. Adding a location adds a third:
`regional`, 796 of 1 862 on Totaljobs "software developer in-london".

So every command here prints the split, and `search` refuses to stay quiet when
the padding is the majority. The honest reading of a page is *main*, and *main*
is not what you counted.

THE OTHER CONSTRAINT IS THE TRANSPORT. A request to this platform can fail
**with no HTTP status at all** — `HTTP/2 stream not closed cleanly:
INTERNAL_ERROR`, or a read timeout. It hits cold ad-page requests over HTTP/2,
and it hits any host after a burst. It is not a 429, not a 403, and not a page:
a client that reads "no status" as a network blip will retry for ever.

`urllib` speaks HTTP/1.1 only, which is why this script does not see the first
form. It still sees the second, so it retries **once**, slowly, and then stops
and says the sweep was truncated. Never loop.

Everything here was verified against the live sites on **2026-09-02**.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import collections
import html as html_mod
import json
import re

from _decode import decode_body
from _ldjson import absent_reason, postings

from _match import classify as mark, share
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _robots import allowed as robots_allowed, full_path

from _zero import zero_note


from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

# `pages` is the number of result pages robots.txt leaves open, per site, and
# they are not the same number — see stepstone.md, *The depth is a per-site
# field*. `None` means the site's own robots.txt reopens `page=` when the query
# carries `q=`, so the depth is the result set.
SITES = {
    "totaljobs":    dict(host="www.totaljobs.com", country="GB", lang="en-GB",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=5,
                         inventory="uk"),
    "jobsite":      dict(host="www.jobsite.co.uk", country="GB", lang="en-GB",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=1,
                         inventory="uk"),
    "caterer":      dict(host="www.caterer.com", country="GB", lang="en-GB",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=None,
                         inventory="uk"),
    "irishjobs":    dict(host="www.irishjobs.ie", country="IE", lang="en-IE",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=None,
                         inventory="ie"),
    "nijobs":       dict(host="www.nijobs.com", country="GB-NIR", lang="en-GB",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=None,
                         inventory="ie"),
    "jobs-ie":      dict(host="www.jobs.ie", country="IE", lang="en-IE",
                         seg="/jobs", ad="/job/x/y-job{id}", pages=None,
                         inventory="ie"),
    "stepstone-de": dict(host="www.stepstone.de", country="DE", lang="de-DE",
                         seg="/jobs", pages=1, inventory="de",
                         ad="/stellenangebote--x--{id}-inline.html"),
    "stepstone-at": dict(host="www.stepstone.at", country="AT", lang="de-AT",
                         seg="/jobs", pages=1, inventory="at",
                         ad="/stellenangebote--x--{id}-inline.html"),
    "stepstone-be": dict(host="www.stepstone.be", country="BE", lang="en-BE",
                         seg="/jobs", pages=1, inventory="be",
                         ad="/jobs--x--{id}-inline.html"),
    "stepstone-nl": dict(host="www.stepstone.nl", country="NL", lang="nl-NL",
                         seg="/vacatures", pages=1, inventory="nl",
                         ad="/banen--x--{id}-inline.html"),
}

# Not a board. 50 of 50 cards on cwjobs.co.uk/jobs/software-developer link to
# www.totaljobs.com/job/…, none to cwjobs.co.uk, and its ids resolve on
# Totaljobs. Sweeping it duplicates Totaljobs by construction.
NOT_A_BOARD = {
    "cwjobs": ("cwjobs.co.uk is a filtered view of Totaljobs, not a separate "
               "board: 50 of 50 result cards link to www.totaljobs.com/job/…, "
               "0 to cwjobs.co.uk (measured 2026-09-02). Sweep `totaljobs` "
               "instead — every CWJobs ad is in it."),
}

# Salary strings that are the field being filled with the word "empty".
# 73 of 100 IrishJobs cards said "€ Not Disclosed"; Totaljobs says
# "Unspecified", "Competitive" and "Negotiable".
UNDISCLOSED = re.compile(
    r"not disclosed|unspecified|competitive|negotiable|doe|on application",
    re.I)

CARD = re.compile(r'<article\b[^>]*id="job-item-(\d+)"[^>]*>(.*?)</article>',
                  re.S)
TAG = re.compile(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*?(/?)>")
VOID = {"br", "img", "input", "path", "use", "source", "meta", "hr"}
PAYLOAD = re.compile(r'data-atx-onpageview-payload="([^"]+)"')


# #1398 T5 lot 6: what a `search` run must produce to count as working — measured LIVE on
# 2026-12-07 06:26Z (`search --site stepstone-de --keyword Informatiker --pages 1`): title, url, ledger_id filled on every one of the 25 records.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("search",)}


def sweep_exit_code(truncated):
    """0 when the sweep finished, 6 when the platform cut it short.

    **Until 2026-09-08 this decision did not exist**: the sweep printed «&nbsp;THE
    SWEEP IS INCOMPLETE&nbsp;» and exited 0, so a caller reading the status
    recorded an interrupted sweep — zero advertisements included — as a
    success. *An honest line on a channel nobody reads programmatically
    protects nobody.*

    **6 is this repository's existing code for a partial result**, not a new
    one. It is a function rather than an inline `sys.exit` so that both
    branches can be exercised without the platform: the complete path must
    still return 0, and a test that only ever saw the truncated path would be
    the unexercised species.
    """
    return 6 if truncated else 0


FACTS = {
    "name": "the name did not resolve, so nothing was asked",
    "refused": "the connection was refused, so nothing was read",
    "silence": "nothing came back before the deadline",
    "other": "the transport failed in a way this script does not name",
}


def transport_fact(exc):
    """Which transport fact we OBSERVED — never what the host «does».

    **Three different facts used to print one sentence** (#1143, 2026-10-20).
    `urllib` wraps the real cause in `URLError.reason`, and a name that does
    not resolve, a refused connection and a host that reads nothing back are
    three findings, not one. `other` is NAMED rather than folded into its
    nearest neighbour: when a sort has a default case, the one that fails
    visibly is the one to pick, and this default would produce a false
    DIAGNOSIS rather than a false permission.
    """
    reason = getattr(exc, "reason", exc)
    if isinstance(reason, socket.gaierror):
        return "name"
    if isinstance(reason, ConnectionRefusedError):
        return "refused"
    if isinstance(reason, (TimeoutError, socket.timeout)):
        return "silence"
    return "other"


def connection_probe(host, port=443, timeout=10):
    """One TCP connect, carrying NO identity: no request, no `User-Agent`.

    It exists because the exception cannot answer the question. A read
    timeout and a CONNECT timeout both surface as `TimeoutError`, so
    «nothing came back» does not establish that the host accepted us — and
    that difference IS the finding: a host that refuses the connection is a
    transport fact, a host that ACCEPTS it and reads nothing back is
    answering our identity with silence.

    Taken ONCE per host and only after the HTTP attempts have already
    failed, so it is a measurement and not a retry — and it sends nothing
    that could be varied, which is what #1143 point 4 forbids.
    """
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, None
    except OSError as exc:
        return False, exc


def silence_report(url, host, probe_ok, why=None):
    """The line a sweep prints when nothing came back, and it is a FUNCTION
    so that it can be exercised: a message is a property of the RUN, and a
    case that looks for it in the source asserts the wrong object.
    """
    if probe_ok:
        return (f"{url}: no HTTP status on the retry either, and NOTHING on "
                f"this host has answered us. A plain TCP connect to "
                f"{host}:443 SUCCEEDS, so the name resolves and the host "
                f"accepts us: what we observed is a host that takes our "
                f"connection and reads nothing back to us. This is NOT an "
                f"empty board and NOT a board that is down — neither was "
                f"measured. What this does NOT establish is why, and nothing "
                f"further is sent from here.")
    return (f"{url}: no HTTP status on the retry either, and a plain TCP "
            f"connect to {host}:443 fails too ({why}). What we observed is a "
            f"transport that does not reach this host; what follows is "
            f"INCOMPLETE.")


def sweep_ending(truncated, unanswered):
    """THREE endings, where the old pair could not tell two of them apart:
    `complete` · `truncated`, the host answered and then stopped ·
    `unanswered`, the host accepted every connection and answered none.

    **The exit code stays 6 for both partial endings, and that is a choice
    with a declared residue.** 6 is this repository's code for a partial
    result and both endings are partial, so a caller reading only the status
    still cannot tell WHICH partial ending it got; that discriminant lives
    in the line. Inventing a fourth code would be a contract change this
    issue did not ask for — it asks that the REPORT carry the third ending.
    """
    if unanswered:
        return "unanswered"
    return "truncated" if truncated else "complete"


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)

def _robots_gate(url, tag, exit_code=7):
    """Ask before fetching — per host and **per path**. Issues #100, #101.

    `verdict()` answers *is this host closed in one block*. **A site that
    refuses its ad path while leaving its root open passes that and refuses
    every advertisement** — `empleate.gob.hn` does exactly that, closing
    `/Vacantes/` to `User-agent: *` with `/` absent.

    It sits **inside the fetch function**, so every request is covered rather
    than the first one, and a refusal **stops the command** with exit 7 and the
    module's own words. **This adapter decides nothing about what a refusal
    means** — deciding is what turns a check into a decoration.
    """
    parts = urllib.parse.urlsplit(url)
    if not parts.netloc:
        return None
    a = robots_allowed(parts.netloc, full_path(parts))
    # **An unknown is not a refusal, and `not None` is `True` for both.**
    # Exit 7 says *the rules refuse this path*; exit 8 says *the rules could
    # not be read*. Flattening them tells a sweep that an editor closed a host
    # when nobody knows — and 24 hosts carry the empty-`202` signature that
    # produces exactly this state, so the miscount would be 24 refusals that
    # do not exist. **Dying in both cases stays right; what the dying process
    # declares does not.**
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", 8)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", exit_code)
    if a.get("requested_host") and a["host"] != a["requested_host"]:
        # **The tag, not a name copied with the function.** Twelve
        # adapters printed `[hellowork]` here, so a cross-host redirect on
        # `stepstone.de` or `hays.fr` announced itself as another board.
        print(f"[{tag}] robots.txt for {a['requested_host']} was read from "
              f"{a['host']} — a redirect crossed hosts. A platform that has "
              f"been renamed reaches an adapter this way before it reaches it "
              f"as a rename.", file=__import__("sys").stderr)
    return a



def note(msg):
    print(f"[stepstone] {msg}", file=sys.stderr)


class Session:
    """One host, one cookie jar, one pace.

    The first request to a host is a plain result list — warming it costs
    nothing and the platform answers ad URLs more reliably afterwards.
    """

    def __init__(self, site, delay=2.0):
        self.s = SITES[site]
        self.name = site
        self.delay = delay
        self.jar = {}
        self.last = 0.0
        self.truncated = False
        self.answered = 0
        self.unanswered = False

    def get(self, path, referer=None, retry=True):
        url = f"https://{self.s['host']}{path}"
        _robots_gate(url, 'stepstone')
        wait = self.delay - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
            "Accept-Language": self.s["lang"] + ",en;q=0.8",
        })
        if self.jar:
            req.add_header("Cookie", "; ".join(
                f"{k}={v}" for k, v in self.jar.items()))
        if referer:
            req.add_header("Referer", f"https://{self.s['host']}{referer}")
        try:
            with _gated.urlopen(req, timeout=45) as r:
                for raw in r.headers.get_all("Set-Cookie") or []:
                    k, _, v = raw.split(";")[0].partition("=")
                    self.jar[k.strip()] = v.strip()
                self.last = time.time()
                self.answered += 1
                return decode_body(r.read(), r.headers)[0]
        except urllib.error.HTTPError as exc:
            self.last = time.time()
            self.answered += 1          # a status IS an answer, 404 included
            if exc.code == 404:
                return None
            die(f"{url}: HTTP {exc.code}")
        except (urllib.error.URLError, OSError) as exc:
            # No status code, and WHICH fact it was decides the reading.
            self.last = time.time()
            fact = transport_fact(exc)
            # After a silence the common opener has already asked twice, and it sends nothing more to this host (#2327): a
            # retry from here would wait for nothing, and its failure would hide the fact observed.
            if retry and not _gated.stopped(self.s["host"]):
                note(f"{url}: no HTTP status, {FACTS[fact]} ({exc}) — one "
                     f"slow retry, then the sweep stops. This is never a "
                     f"retry loop.")
                time.sleep(15)
                return self.get(path, referer=referer, retry=False)
            self.truncated = True
            if fact == "silence" and not self.answered:
                ok, why = connection_probe(self.s["host"])
                self.unanswered = bool(ok)
                note(silence_report(url, self.s["host"], ok, why))
            else:
                note(f"{url}: no HTTP status "
                     f"({FACTS[fact]}). What we read from this host stops "
                     f"here; what follows is INCOMPLETE.")
            return None


def inner(block, at):
    """Text of the element carrying data-at="<at>", nesting and icons removed."""
    m = re.search(r'<([a-zA-Z][\w-]*)\b[^>]*data-at="%s"[^>]*?(/?)>'
                  % re.escape(at), block)
    if not m or m.group(2) == "/":
        return None
    name, depth, end = m.group(1), 1, len(block)
    for t in TAG.finditer(block, m.end()):
        if t.group(2).lower() != name.lower():
            continue
        if t.group(3) == "/" or t.group(2).lower() in VOID:
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            end = t.start()
            break
    text = re.sub(r"<(style|svg)[^>]*>.*?</\1>", " ", block[m.end():end],
                  flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return html_mod.unescape(re.sub(r"\s+", " ", text)).strip() or None


def payload(page):
    """The list's own analytics blob: the totals, and how padded they are."""
    m = PAYLOAD.search(page or "")
    if not m:
        return {}
    try:
        d = json.loads(html_mod.unescape(m.group(1)))
    except ValueError:
        return {}
    ext = {}
    for part in (d.get("searchResultsJobCountByExtension") or "").split(","):
        k, _, v = part.partition(":")
        if v.isdigit():
            ext[k] = int(v)
    return {
        "total": d.get("searchResultsTotalJobCount"),
        "shown": d.get("searchResultsDisplayedJobCount"),
        "page": d.get("searchResultsDisplayedPageNumber"),
        "location": d.get("searchResultsLocationSearched"),
        "extension": ext,
    }


def slug(text):
    return urllib.parse.quote(re.sub(r"[^a-z0-9]+", "-",
                                     (text or "").lower()).strip("-"))


def list_path(site, keyword, location=None, page=1):
    s = SITES[site]
    path = s["seg"] + "/" + slug(keyword) if keyword else s["seg"]
    if location:
        path += "/in-" + slug(location)
    if page > 1:
        path += f"?page={page}"
    return path


def classify(row, keyword, location):
    """Mark ONE card, from the card's own title and location.

    The payload counts the padding but does not say which card is which
    (`report_mix`), so this is the only per-row attribution available. **The
    test itself now lives in `_match.py`**, shared with every adapter that
    knows what was searched for: this file had the only copy, and a rule kept
    private is how it becomes a habit in one script and a bug in ten (#62,
    #65). Its three known weaknesses are documented there, and they are why
    only `literal` is asserted.
    """
    return mark(row.get("title"), row.get("location_text"), keyword, location)


def card(site, ident, block):
    s = SITES[site]
    salary = inner(block, "job-item-salary-info")
    disclosed = bool(salary) and not UNDISCLOSED.search(salary) \
        and bool(re.search(r"\d", salary))
    return {
        "id": ident,
        "ledger_id": f"{site}:{ident}",
        # The slug in an ad URL is decorative: /job/x/y-job<id> answers 200 on
        # every UK/IE site, and --x--<id>-inline.html on every StepStone one.
        "url": f"https://{s['host']}" + s["ad"].format(id=ident),
        "site": site,
        "country": s["country"],
        "inventory": s["inventory"],
        "title": inner(block, "job-item-title"),
        "company": inner(block, "job-item-company-name"),
        "location_text": inner(block, "job-item-location"),
        # Absent from the card on all four StepStone domains — the element is
        # not rendered at all, which is not the same as an empty salary.
        "salary_text": salary,
        # False when the field is present and says "Not Disclosed",
        # "Competitive", "Negotiable" — a filled field meaning empty.
        "salary_disclosed": disclosed if salary is not None else None,
        "posted_text": inner(block, "job-item-timeago"),
        "work_from_home": 'data-at="job-item-work-from-home"' in block,
    }


def read_list(sess, site, keyword, location, page):
    path = list_path(site, keyword, location, page)
    body = sess.get(path, referer=list_path(site, keyword, location, 1)
                    if page > 1 else None)
    if body is None:
        return [], {}
    rows = []
    for i, b in CARD.findall(body):
        row = card(site, i, b)
        row["match"], row["match_reason"] = classify(row, keyword, location)
        rows.append(row)
    return rows, payload(body)


def report_mix(meta, where):
    ext = meta.get("extension") or {}
    total = ext.get("total") or meta.get("total")
    main = ext.get("main")
    if main is None or not total:
        return
    parts = ", ".join(f"{k} {v}" for k, v in ext.items() if k != "total")
    note(f"{where}: {total} reported — {parts}")
    if main < total:
        pct = 100 - main * 100 // total
        note(f"{where}: {pct}% of what this board reports is NOT a literal "
             f"match. `semantic` is the platform's own related-ads padding "
             f"and `regional` is outside the location asked for. The cards "
             f"do not say which is which — treat `main` ({main}) as the "
             f"answer and read the rest as suggestions.")


def cmd_count(a):
    sess = Session(a.site, a.delay)
    _, meta = read_list(sess, a.site, a.keyword, a.location, 1)
    if not meta:
        if sess.unanswered:
            die("no analytics payload because NOTHING answered: this host "
                "accepted our connection and sent nothing back. This is "
                "neither an empty search nor markup that moved — neither "
                "was measured.")
        die("no analytics payload on the result list — either the search "
            "returned nothing or the markup moved. Re-verify stepstone.md.")
    report_mix(meta, a.site)
    print(json.dumps({
        "site": a.site,
        "country": SITES[a.site]["country"],
        "query": {"keyword": a.keyword, "location": a.location},
        "reported": meta.get("total"),
        "literal_matches": (meta.get("extension") or {}).get("main"),
        "extension": meta.get("extension"),
        "location_resolved": meta.get("location"),
    }, ensure_ascii=False))


def cmd_search(a):
    s = SITES[a.site]
    cap = a.pages if a.pages else (s["pages"] or 20)
    if s["pages"] and a.pages and a.pages > s["pages"]:
        die(f"{a.site} reopens {s['pages']} result page(s) to `*` in its own "
            f"robots.txt and no more. Narrow the search instead of asking for "
            f"page {a.pages}; see stepstone.md.")
    sess = Session(a.site, a.delay)
    seen, kept, meta = set(), 0, {}
    marks = collections.Counter()
    for page in range(1, cap + 1):
        rows, m = read_list(sess, a.site, a.keyword, a.location, page)
        if page == 1:
            meta = m
            report_mix(m, a.site)
        if not rows:
            note(f"page {page} returned no cards — stopping.")
            break
        for c in rows:
            if c["id"] in seen:
                continue
            seen.add(c["id"])
            marks[c["match"]] += 1
            print(json.dumps(c, ensure_ascii=False))
            kept += 1
            if a.limit and kept >= a.limit:
                break
        if a.limit and kept >= a.limit:
            break
    total = meta.get("total")
    ext = meta.get("extension") or {}
    main = ext.get("main")
    if kept == 0:
        note(zero_note("stepstone", what=a.keyword, where=a.location))
    note(f"{kept} ads returned from {a.site}; the board reported {total} "
         f"({main} literal).")
    note("marked per card: "
         + ", ".join(f"{k} {v}" for k, v in marks.most_common()))
    if kept and marks["literal"] < kept:
        note(f"{kept - marks['literal']} of the {kept} rows written are "
             f"flagged as padding rather than matches. The flag is a literal "
             f"test on the card's own title and location — see stepstone.md, "
             f"*Marking a card*, for the three ways it is wrong.")
    # The payload's own split is the control: when the per-card share drifts
    # far from what the site reports, the heuristic has, not the site.
    if kept and main is not None and total:
        site_share = main * 100 // total
        mine = marks["literal"] * 100 // kept
        if abs(site_share - mine) > 25:
            note(f"the per-card marking ({mine}% literal) and the site's own "
                 f"payload ({site_share}% main) disagree by more than 25 "
                 f"points. Trust the payload for the shape of the board and "
                 f"treat the per-card flags as suspect on this search — a "
                 f"keyword in another language does exactly this.")
    ending = sweep_ending(sess.truncated, sess.unanswered)
    if ending == "unanswered":
        note("THE SWEEP RAN NOTHING — this host accepted our connection on "
             "every attempt and sent nothing back. Do not read this as an "
             "empty board, and do not read it as a board that is down: "
             "NEITHER was measured. Re-running changes nothing by itself.")
    elif ending == "truncated":
        note("THE SWEEP IS INCOMPLETE — the host answered and then stopped. "
             "Re-run later at a slower --delay rather than immediately.")
    sys.exit(sweep_exit_code(sess.truncated))


def cmd_ad(a):
    sess = Session(a.site, a.delay)
    s = SITES[a.site]
    # Warm the host: a cold ad request is the one that has been seen to fail
    # without a status code.
    sess.get(s["seg"] + "/")
    body = sess.get(s["ad"].format(id=a.id), referer=s["seg"] + "/")
    if body is None:
        die(f"{a.site}: ad {a.id} did not answer. A 404 here means the ad is "
            f"gone; no status at all means the platform went quiet.", 3)
    # One reader for every board's ld+json: tolerant of the quote style
    # on the script tag, and strict=False on the parse. Issue #76.
    posting = (postings(body) or [None])[-1]
    if posting is None:
        why = absent_reason(body)
        die(f"{a.site}: ad {a.id} answered but carries no JobPosting "
            f"JSON-LD — {why.text} That is the one thing every ad on this "
            f"platform had on 2026-09-02, so re-verify stepstone.md before "
            f"trusting the parse.", 2 if why.our_fault else 3)
    org = posting.get("hiringOrganization") or {}
    print(json.dumps({
        "id": a.id,
        "ledger_id": f"{a.site}:{a.id}",
        "url": f"https://{s['host']}" + s["ad"].format(id=a.id),
        "title": posting.get("title"),
        "company": org.get("name"),
        "description": posting.get("description"),
        "description_chars": len(posting.get("description") or ""),
        "posted": (posting.get("datePosted") or "")[:10] or None,
        # Present on 60 of 60 ads sampled across six sites — a real expiry,
        # which is more than most boards here carry.
        "expires": (posting.get("validThrough") or "")[:10] or None,
        "employment_type": posting.get("employmentType"),
        "direct_apply": posting.get("directApply"),
        "industry": posting.get("industry"),
        "location": posting.get("jobLocation"),
        # 11 of 12 on Totaljobs, 0 of 12 on Caterer, IrishJobs, NIJobs and all
        # four StepStone sites. On those, the card's salary is the only one.
        "base_salary": posting.get("baseSalary"),
    }, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, h in (("count", cmd_count, "how many match, and how many of "
                                             "those are literal matches"),
                        ("search", cmd_search, "read the result cards"),
                        ("ad", cmd_ad, "read one ad by id")):
        c = sub.add_parser(name, help=h)
        c.add_argument("--site", required=True,
                       choices=sorted(SITES) + sorted(NOT_A_BOARD))
        c.add_argument("--delay", type=float, default=2.0,
                       help="seconds between requests. The platform goes "
                            "silent under a burst — do not go below 2")
        if name == "ad":
            c.add_argument("--id", required=True)
        else:
            c.add_argument("--keyword")
            c.add_argument("--location",
                           help="a place name; it becomes an /in-<place> path "
                                "segment. Adds a `regional` extension to the "
                                "count — ads outside it, served anyway")
        if name == "search":
            c.add_argument("--limit", type=int)
            c.add_argument("--pages", type=int,
                           help="result pages to read. Capped per site by that "
                                "site's own robots.txt")
        c.set_defaults(func=fn)
    a = p.parse_args()
    if a.site in NOT_A_BOARD:
        die(NOT_A_BOARD[a.site])
    if a.cmd in ("count", "search") and not a.keyword and not a.location:
        die("give --keyword or --location. The bare result list is the whole "
            "board, and this platform pads a result list with ads that do not "
            "match the search.")
    a.func(a)


if __name__ == "__main__":
    main()
