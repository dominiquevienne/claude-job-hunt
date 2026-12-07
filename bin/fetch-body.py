#!/usr/bin/env python3
"""Fetch one URL and write the body **with its provenance**. — #158

    bin/fetch-body.py https://host.example/robots.txt -o scratch/h.txt
    bin/fetch-body.py https://host.example/sitemap.xml -o s.xml --allow-refusal

**Use this instead of an ad-hoc script.** That is the whole point: the bodies
lost on 2026-09-05 were not written by any adapter — *no adapter in this
repository writes a fetched body to disk at all* — they were written by
one-off scripts in a scratchpad, and every one of them is now unattributable.
An audit of one session's scratchpad the same day: **365 bodies, 0 with
provenance.**

WHAT THIS DOES THAT AN AD-HOC SCRIPT KEEPS FORGETTING

**1. It asks the guard on the exact URL, host included.** Not the root. A
sitemap can live on a host the guard has never seen — `merojob.com` declares
its own on `sg.merojob.com` — and a path declared somewhere other than
`/sitemap.xml` is covered by no verdict taken at the root.

**2. It declares this project's identity.** `_ua.UA`, never a browser string.
A tool's identity appears nowhere in its output, so it is verified rather than
observed — and one draft script sent Chrome for a whole day while the module
beside it declared itself properly.

**3. It tests the HTTP code, and records it either way.** A readable body is
not an answer: a 403 page once entered a fingerprint table as *"5 587 bytes of
robots.txt"*, md5 included, and that false success then invented a cause for
itself that took four measurements to demolish. Here a non-200 is written
**with its status in the record** and reported on stderr; nothing is silently
promoted to a success.

**4. It honours `Crawl-delay` when the host sets one.** `ejob.az` names
`ClaudeBot` to give it `Crawl-delay: 5` and forbids it nothing — named,
allowed, conditioned.

**5. It POSTs when a board's search is a POST.** — #999, reported by `cd` on
2026-10-05 while measuring Emprego Xunta (Galicia), the first board of the #949
campaign whose search is not a GET.

    bin/fetch-body.py https://host.example/search -o s.html \\
        --method POST --form q=plombier --form page=1

**Until then this tool only did GET, so that one board forced the single thing
`CLAUDE.md` §3 bis forbids: a hand-rolled fetch.** *The rule had a hole, and
the hole produced the behaviour the rule was written against.* The alternative
— a POST in each adapter — was declined on a precedent rather than on taste:
**two adapters once failed to send our declaration, and the audit counted what
obeyed rather than what escaped.** Four disciplines that live in one place can
be mutated; four disciplines copied ninety-nine times get dropped one at a
time.

**The guard does not change in kind, and that is a statement about
`robots.txt` rather than an omission:** the file speaks about paths, not about
methods, so the verdict that governs a GET of `/search` governs a POST of
`/search`. There is no second question to ask and no flag to ask it with.
`Crawl-delay` is honoured the same way.

**A POST'S PROVENANCE IS INCOMPLETE WITHOUT WHAT WAS SENT — AND THAT IS THE
TRAP**

A GET is fully described by its URL, and we compose the URL. A request body is
the first thing in this tool that **can carry the candidate's own search** —
their trade, their city, the employer they are chasing — and the sidecar sits
in the repository's reach.

So the body is recorded as a **schema**: field names, their count, the length
of each value, and a digest **over the names**. Never a value, and
**deliberately no digest of the body**: `q=plombier` carries a dozen bits, so
an md5 there is a dictionary lookup away from the term it was meant to hide.
The rule and its floor live in `_provenance.sent_summary`, with the guard that
mutating it reddens.

WHAT IT REFUSES

A path the rules refuse is **not fetched**, and there is no flag for that.
`--allow-refusal` is about the *HTTP* status: it lets a 4xx/5xx body be saved
for study, which is legitimate and was never the problem — the problem was
calling it a success.

**A method this tool does not know is refused rather than passed through.** A
`--method DELETE` would be a write against somebody else's host, and nothing in
measuring a board needs one.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "skills", "job-scan", "scripts"))

from _provenance import (record, rules_refusal, save,  # noqa: E402
                         sent_summary, transport_failure, vendor_headers,
                         cache_state)
import _tls                           # noqa: E402
from _robots import (allowed, full_path, rules_fingerprint,  # noqa: E402
                     verdict, wire_url)
from _ua import UA                    # noqa: E402


class RedirectRefused(Exception):
    """A redirect whose TARGET the rules refuse, or cannot decide (#1605)."""

    def __init__(self, decision, target, code):
        super().__init__(target)
        self.decision, self.target, self.code = decision, target, code


class GatedRedirect(urllib.request.HTTPRedirectHandler):
    """**A redirect is a NEW request, and the guard is taken again on its target.**

    #1605, 2026-12-07 12:45Z: `https://www.zhaopin.com/sou/jl530/` answered 30x to
    `/jobs/?jl=530`, which `Disallow: /*?*` refuses. The default opener followed it,
    and the guard had been taken on the requested URL only; the record named the
    target in `final_url` and the packet had already left. Here the guard runs on
    EVERY target, host included -- a redirect may change host, and then it is that
    host's rules that decide -- and a refusal or an unknown stops the chain BEFORE
    the request is built. The model is `zhaopin.py`'s handler (PR #1604)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        t = urllib.parse.urlsplit(target)
        g = allowed(t.netloc, full_path(t))
        if not g["allowed"]:
            raise RedirectRefused(g, target, code)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _urlopen(req, timeout=None, context=None):
    """`urlopen`'s signature, through an opener whose redirects are GATED.

    `urlopen(context=…)` builds its own opener with the default redirect handler,
    so it cannot carry the guard; this is the one call every fetch goes through."""
    https = (urllib.request.HTTPSHandler(context=context) if context is not None
             else urllib.request.HTTPSHandler())
    return urllib.request.build_opener(GatedRedirect, https).open(req, timeout=timeout)

# **Three codes for three facts, and they are not interchangeable.** This
# repository spent a day establishing that a refusal written in the rules, an
# unreadable rules file, and a server refusing a permitted path are different
# things; the exit codes keep them apart:
#
#     7  the RULES refuse this path            `api.adzuna.com`
#     8  INDETERMINATE — rules unreadable      a 2xx-not-200 on robots.txt (since #283 a 403 or a timeout there OPENS)
#     2  the TRANSPORT refuses a path the rules PERMIT
#
# **The third was the one with no code of its own**, and it now takes `2`
# rather than `7`. Answering `7` there would say *the host wrote a refusal*
# about a host whose file grants the path — collapsing the distinction that
# decides whether the browser branch even applies.
EXIT_HTTP, EXIT_REFUSED, EXIT_UNKNOWN = 2, 7, 8


def decoded(body, encoding):
    """`(body, encoding_or_None)` — the bytes a reader would see.

    **A record of compressed bytes describes the transfer, not the document.**
    `apec.fr` answers gzip without being asked: 14 171 bytes on the wire for a
    65 551-byte page. Two things follow, and the second is the heavy one.

    A `grep` over such a body returns **no match and no error** — a negative
    manufactured by an encoding, and one was published as *"apec serves no
    total"* before it was caught.

    And an md5 taken there compares transfers. **Two identical responses
    compressed differently give different `bytes` and different `md5` for the
    same document** — a third road to the false *"the file changed"*, after
    this morning's stripped trailing newline and a render stamp.

    So the record describes the decoded body, and **names the encoding it
    undid** rather than silently erasing it: `encoded_bytes` keeps what came
    off the wire, because a transfer size is a real fact about a host and the
    point is to stop the two being one number.
    """
    if not encoding or encoding == "identity":
        return body, None
    try:
        if encoding in ("gzip", "x-gzip"):
            import gzip
            return gzip.decompress(body), encoding
        if encoding == "deflate":
            import zlib
            try:
                return zlib.decompress(body), encoding
            except zlib.error:
                return zlib.decompress(body, -zlib.MAX_WBITS), encoding
        # **`br` is not decoded here, and it is named rather than ignored.**
        # There is no brotli in the standard library and this plugin installs
        # nothing — the repository's own dependency guard caught the import
        # that tried. A caller gets the bytes with the encoding that defeated
        # us attached, which is the honest answer: *undecodable is not
        # unencoded*.
    except Exception:                                       # noqa: BLE001
        # **Undecodable is not the same as unencoded.** The record must not
        # claim a decoded body it does not have; the caller is told which
        # encoding defeated it.
        return body, f"{encoding} (not decoded)"
    return body, f"{encoding} (unknown)"


def shown_token():
    """The name to print for our identity — **not the first word of `UA`.**

    `UA` begins `Mozilla/5.0 (compatible; Claude-User; …)`, which is the
    ordinary convention and is correct on the wire. But `UA.split("/")[0]`
    reports **"Mozilla"**, and this repository has already spent a day on a
    tool that announced a browser: an operator reading that line, or a session
    reading its own output, would see exactly the defect it is meant to
    disprove. *A tool's identity appears nowhere in its output — it is
    verified, never observed*, and a summary line is output like any other.
    """
    m = re.search(r"(Claude-[A-Za-z-]+|ClaudeBot)", UA)
    return m.group(1) if m else UA


# **`wire_url` vit desormais dans `_robots`**, avec `full_path`, parce qu'elle a
# ete ecrite trois fois : ici, dans `adecco.py` cinq jours plus tot, et dans
# l'adaptateur du board qui l'a fait decouvrir. **99 adaptateurs construisent
# leur propre `Request`** et ne recevaient rien d'un correctif pose ici.



def extra_headers(pairs, reserved):
    """`--header NAME=VALUE` pairs, refusing the ones this tool sets itself.

    **`reserved` is passed in rather than known here, because the caller
    DERIVES it from the headers it has actually built.** A list of reserved
    names composed by hand omits a member and the omission leaves no trace
    (`CLAUDE.md` §5) — and the member that would be omitted is the one that
    matters: `User-Agent`. *One draft script sent Chrome for a whole day while
    the module beside it declared itself properly, and a tool's identity
    appears nowhere in its output, so it is verified rather than observed.*

    The refusal is ABSOLUTE: a guard with one declared exception gets a second
    one, and this one guards our declaration of who we are.

    Raises `ValueError` with the message to print; the caller turns that into
    `EXIT_HTTP`, as it does for a malformed `--form`.
    """
    low = {r.lower() for r in reserved}
    out = {}
    for h in pairs or ():
        if "=" not in h:
            raise ValueError(f"--header wants NAME=VALUE, got {h!r}")
        name, value = h.split("=", 1)
        name = name.strip()
        if not name:
            raise ValueError(f"--header with an empty name: {h!r}")
        if name.lower() in low:
            raise ValueError(
                f"--header {name} is set by this tool and cannot be "
                f"overridden; its identity appears nowhere in its output, "
                f"so it is verified rather than observed")
        out[name] = value
    return out

def main():
    # **Nothing here reads standard input, and it is closed anyway.**
    #
    # A shell loop feeding this tool a list of hosts processed seven of eight,
    # and this tool was the suspect. It did not reproduce on any of three exit
    # paths, and the real cause was found the same day and is not here:
    #
    #     the list file had no trailing newline, and `while read` returns
    #     non-zero at such an end-of-file *after assigning the variables*,
    #     so the loop exits and the last line is read and thrown away.
    #
    #     sans_nl.txt  41 bytes  wc -l=2  iterations=2
    #     avec_nl.txt  42 bytes  wc -l=3  iterations=3
    #
    # **One byte, one iteration fewer.** And the check that seemed obvious —
    # count output rows against input rows — is inert against it: `wc -l`
    # counts newlines, so both sides agree on the wrong number. Write lists as
    # `"\n".join(...) + "\n"`, or read them with
    # `while read -r x || [ -n "$x" ]`.
    #
    # Closing stdin stays because the documented use of this tool *is* a loop,
    # and a tool used that way should not be able to become the suspect again.
    try:
        sys.stdin.close()
    except Exception:                                      # noqa: BLE001
        pass
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("url")
    p.add_argument("--sitemaps", action="store_true",
                   help="list the sitemaps this host declares, and stop. Reads "
                        "only robots.txt, writes nothing unless -o is given, "
                        "and fetches none of what it finds")
    p.add_argument("-o", "--out",
                   help="where the body goes; the provenance goes beside it")
    p.add_argument("--allow-refusal", action="store_true",
                   help="save a non-200 body too — with its status recorded, "
                        "which is the point")
    p.add_argument("--timeout", type=float, default=45)
    p.add_argument("--json", action="store_true",
                   help="emit the provenance record on stdout instead of the "
                        "path — so a caller need not parse prose or re-read a "
                        "file it just wrote")
    # **GET and POST, and nothing else.** A method this tool does not know is
    # refused rather than forwarded: `DELETE` against somebody else's host is
    # not a measurement, and no board needs one. #999.
    p.add_argument("--method", default="GET", choices=("GET", "POST"),
                   help="GET (default) or POST — a board whose search is a "
                        "POST is measured with this, not by hand")
    p.add_argument("--form", action="append", metavar="NAME=VALUE",
                   help="one form field; repeat for each. Builds an "
                        "`application/x-www-form-urlencoded` body. **Values "
                        "never reach the provenance file** — see "
                        "`_provenance.sent_summary`")
    p.add_argument("--data", metavar="BODY|@FILE",
                   help="the raw request body, or @path to read it from a "
                        "file. Pair it with --content-type")
    p.add_argument("--content-type",
                   help="declared Content-Type of the body "
                        "(default: application/x-www-form-urlencoded)")
    # **An extra request header, because a server action is addressed by one.**
    # #670: TMCARS paginates through a Next.js server action, which is reached
    # by `Next-Action: <id>` on the page's own path — not by a query string and
    # not by `/api/`, which that host refuses in writing. Until this option the
    # only way to send it was the one thing `CLAUDE.md` §3 bis forbids: a
    # hand-rolled fetch. *That is the same hole #999 closed one dimension over,
    # and the hole produced the behaviour the rule was written against.*
    p.add_argument("--header", action="append", metavar="NAME=VALUE",
                   help="one extra request header; repeat for each. The "
                        "headers this tool sets itself cannot be overridden. "
                        "**Values never reach the provenance file** — only "
                        "the names, for the same reason as --form")
    a = p.parse_args()

    if not a.sitemaps and not a.out:
        print("ERROR: -o is required unless --sitemaps", file=sys.stderr)
        return EXIT_HTTP

    # **The combinations that can only mean a mistake are refused in the code,
    # not left to discipline** — and the refusal says which one.
    if a.form and a.data:
        print("ERROR: --form and --data both given; the body would be one of "
              "them and the record would describe the other",
              file=sys.stderr)
        return EXIT_HTTP
    # **`a.data` peut valoir la chaine VIDE, et une chaine vide est FAUSSE.** Les deux
    # portes ci-dessous tenaient sur la veracite, et leurs defauts etaient OPPOSES :
    # celle-ci laissait passer `--method GET --data ''`, puis `:344` construisait
    # `payload = b""`, et `urllib` fait d'un `data is not None` un POST — donc un POST
    # partait pendant que la provenance enregistrait GET. Mesure : `Request(u, data=b"")`
    # rend `get_method() == "POST"`, ce que le commentaire de `:478` affirmait deja sans
    # que cette ligne en tienne compte. Un outil dont l'objet EST la provenance ne peut
    # pas mentir sur la methode.
    if a.method == "GET" and (a.form or a.data is not None):
        print("ERROR: a body was given with --method GET. A GET carries its "
              "whole request in the URL, which is why its provenance is "
              "complete; pass --method POST.", file=sys.stderr)
        return EXIT_HTTP
    # Et celle-ci REFUSAIT `--data ''`, c'est-a-dire l'echappatoire que son propre
    # message prescrit — rouge sur l'usage correct, et sur le seul usage qu'elle nomme.
    if a.method == "POST" and not a.form and a.data is None:
        print("ERROR: --method POST with no --form and no --data. An empty "
              "POST is almost always a forgotten argument; pass --data '' if "
              "it is really what the board wants.", file=sys.stderr)
        return EXIT_HTTP
    if a.header:
        bad = [h for h in a.header if "=" not in h]
        if bad:
            print(f"ERROR: --header wants NAME=VALUE, got {bad[0]!r}",
                  file=sys.stderr)
            return EXIT_HTTP
        blank = [h for h in a.header if not h.split("=", 1)[0].strip()]
        if blank:
            print(f"ERROR: --header with an empty name: {blank[0]!r}",
                  file=sys.stderr)
            return EXIT_HTTP

    payload, ctype = None, None
    if a.form:
        bad = [f for f in a.form if "=" not in f]
        if bad:
            print(f"ERROR: --form wants NAME=VALUE, got {bad[0]!r}",
                  file=sys.stderr)
            return EXIT_HTTP
        pairs = [tuple(f.split("=", 1)) for f in a.form]
        payload = urllib.parse.urlencode(pairs).encode("utf-8")
        ctype = a.content_type or "application/x-www-form-urlencoded"
    elif a.data is not None:
        if a.data.startswith("@"):
            try:
                with open(a.data[1:], "rb") as fh:
                    payload = fh.read()
            except OSError as e:
                print(f"ERROR: --data {a.data}: {e}", file=sys.stderr)
                return EXIT_HTTP
        else:
            payload = a.data.encode("utf-8")
        ctype = a.content_type or "application/x-www-form-urlencoded"

    # **Computed once, here, and attached to whichever record is written.** A
    # POST that fails at the transport must still say what it tried to send:
    # the class of record changes, the question «what went out» does not.
    sent = sent_summary(payload, content_type=ctype) if payload is not None \
        else {}
    if a.method != "GET":
        sent = dict(sent, method=a.method)
    # **The names of the extra headers, never their values** — the same line
    # `sent_summary` draws for a body. A `Next-Action` id is public, an
    # `Authorization` would not be, and the record cannot tell them apart.
    if a.header:
        sent = dict(sent, sent_header_names=sorted(
            h.split("=", 1)[0].strip() for h in a.header))
    parts = urllib.parse.urlsplit(a.url)
    if not parts.netloc:
        print(f"ERROR: {a.url} has no host", file=sys.stderr)
        return EXIT_HTTP

    # **The guard is taken on the exact path, in this order, before anything
    # leaves.** Not on the root, and not after.
    g = allowed(parts.netloc, full_path(parts))
    if g["allowed"] is None or not g["allowed"]:
        code = EXIT_UNKNOWN if g["allowed"] is None else EXIT_REFUSED
        print(f"{'INDETERMINATE' if code == EXIT_UNKNOWN else 'REFUSED'}: "
              f"{a.url}: {g['reason']}", file=sys.stderr)
        # **The refusal that leaves no packet is still a measurement.** It was
        # the one class with no trace: `emploi.batiactu.com` closed on exit 7
        # and left nothing, and every host blocked in the rules closes exactly
        # this way. A separate record from the transport's, because there is
        # no response here to describe — only the file that decided, the rule
        # that bit, and the token we would have sent.
        if a.out:
            rules_refusal(a.out, decision=g, url=a.url,
                          rules=rules_fingerprint(parts.netloc),
                          token=shown_token(),
                          # An INDETERMINATE is not a refusal and is not
                          # probed; recording it says which of the two closed
                          # the door.
                          outcome=("indeterminate" if code == EXIT_UNKNOWN
                                   else "refused"),
                          # **Nested, and named for what it is.** Nothing left
                          # the machine here, so flat `sent_*` keys would
                          # claim a request that never happened — the same
                          # reason this record carries `token` as «what we
                          # WOULD have presented» rather than as an identity a
                          # host saw. The schema still belongs in the record:
                          # it says which search was refused.
                          **({"would_have_sent": sent} if sent else {}))
        return code

    if a.sitemaps:
        # **Only the declaration, and nothing it names.** A session wanting a
        # sitemap could compose `/sitemap.xml` or do nothing, while 82 of 187
        # rules bodies say where theirs is. Reading that answer authorises no
        # fetch: whatever comes back still has its own guard to pass, on its
        # own host — `merojob.com` declares its sitemaps on `sg.merojob.com`.
        v = verdict(parts.netloc) or {}
        maps = v.get("sitemaps") or []
        if a.json:
            print(json.dumps({"host": parts.netloc, "sitemaps": maps},
                             ensure_ascii=False))
        else:
            for u in maps:
                print(u)
        if not maps:
            print(f"[fetch-body] {parts.netloc} declares no sitemap. **That is "
                  f"not permission to guess one** — 43.9 % of hosts declare, "
                  f"and the rest have not told us.", file=sys.stderr)
        return 0

    v = verdict(parts.netloc) or {}
    delay = v.get("crawl_delay")
    if delay:
        print(f"[fetch-body] the host asks for {delay}s between requests; "
              f"waiting", file=sys.stderr)
        time.sleep(float(delay))
    if v.get("first_request_delay"):
        # #283, 2026-09-13: the rules file answered 429 or timed out — an
        # absence of rules, and a host that just said «slow down»; wait
        # `Retry-After` or 10 s before this first transport request
        print(f"[fetch-body] the rules file was not read ({v.get('rule_kind')}); "
              f"waiting {v['first_request_delay']}s before the first request", file=sys.stderr)
        time.sleep(float(v["first_request_delay"]))

    # **The same TLS chain the guard uses, or this tool cannot reach a host
    # the guard has already read.** `empleate.gob.es` omits the intermediate
    # its certificate needs; `_tls` supplies it. Until 2026-09-05 the guard
    # imported `_tls` and this tool did not, so it failed
    # `CERTIFICATE_VERIFY_FAILED` **in the same minute the guard declared the
    # host readable at 8 456 bytes** — and `CLAUDE.md` names this tool as the
    # only way to fetch. An asymmetry between the guard and the fetcher makes
    # that rule inapplicable on exactly the hosts that need it most.
    #
    # `context_for` returns `None` for every host but one, and `None` means
    # *use the default*. **Verification stays whole**: `verify=False` is never
    # the alternative, which is the whole point of that module.
    ctx = _tls.context_for(parts.netloc)
    heads_out = {"User-Agent": UA}
    if ctype:
        heads_out["Content-Type"] = ctype
    # **The headers this tool sets itself are inviolable, and the list of them
    # is DERIVED from `heads_out` rather than retyped.** A list composed by hand
    # omits a member and the omission leaves no trace (`CLAUDE.md` §5), and the
    # member that would be omitted here is the one that matters: `User-Agent`.
    # *One draft script sent Chrome for a whole day while the module beside it
    # declared itself properly — so an option that could overwrite our identity
    # would undo discipline 2 of this very tool.* The refusal is ABSOLUTE: a
    # guard with one declared exception gets a second one.
    #
    # `content-type` is named beside the derivation because `--content-type`
    # drives it and `heads_out` carries it only when that option was passed —
    # so deriving alone would leave a second, unrecorded way to set it.
    # `content-type` is named beside the derivation because `--content-type`
    # drives it and `heads_out` carries it only when that option was passed —
    # so deriving alone would leave a second, unrecorded way to set it.
    try:
        heads_out.update(extra_headers(
            a.header, set(heads_out) | {"Content-Type"}))
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return EXIT_HTTP
    # **`method=` is passed explicitly, and the reason is narrower than it
    # first looked.** The draft of this comment said an empty `--data ''` would
    # go out as a GET «because the body is empty» — **the test written to
    # assert that refuted it**: `urllib` keys on `data is not None`, so
    # `data=b""` is already a POST without `method=`. *A claim about a library
    # is a measurement like any other, and this one was mine and wrong.*
    #
    # What `method=` really protects is the case where `payload` is `None` on a
    # POST path — a future `--method POST` that reaches here with no body. Then
    # `urllib` would send a GET while the record said POST, and **nothing in
    # the output would disagree.** The argument list refuses that combination
    # above; this is the second layer, and it is declared as a redundancy
    # rather than presented as a fix.
    req = urllib.request.Request(wire_url(a.url), data=payload,
                                 headers=heads_out, method=a.method)
    try:
        with _urlopen(req, timeout=a.timeout, context=ctx) as r:
            status, body, landed = r.getcode(), r.read(), r.geturl()
            enc = (r.headers.get("Content-Encoding") or "").strip().lower()
            heads = vendor_headers(r.headers)
            # **QUI a repondu, et DEPUIS QUAND — les deux, parce que le second
            # manquait et qu une garde livree le 2026-11-04 decide dessus.** Ce
            # champ est TOUJOURS ecrit, donc son absence d un enregistrement dit
            # « ecrit par un outil qui ne regardait pas » et jamais « regarde,
            # rien trouve ». #1262.
            cache = cache_state(r.headers)
    except RedirectRefused as e:
        g = e.decision
        code = EXIT_UNKNOWN if g["allowed"] is None else EXIT_REFUSED
        print(f"{'INDETERMINATE' if code == EXIT_UNKNOWN else 'REFUSED'}: "
              f"{a.url} answered HTTP {e.code} towards {e.target}, and the rules "
              f"of {urllib.parse.urlsplit(e.target).netloc} say: {g['reason']} "
              f"**The redirect was not followed: no request went to the target.**",
              file=sys.stderr)
        if a.out:
            # Both URLs are named: the one that DID receive a request and
            # answered with a redirect, and the target that received none.
            rules_refusal(a.out, decision=g, url=e.target,
                          rules=rules_fingerprint(
                              urllib.parse.urlsplit(e.target).netloc),
                          token=shown_token(),
                          outcome=("indeterminate" if code == EXIT_UNKNOWN
                                   else "refused"),
                          requested_url=a.url, redirect_status=e.code,
                          redirect_target=e.target,
                          **({"would_have_sent": sent} if sent else {}))
        return code
    except urllib.error.HTTPError as e:
        status, body, landed = e.code, e.read(), e.geturl()
        enc = (e.headers.get("Content-Encoding") or "").strip().lower()
        heads = vendor_headers(e.headers)
        cache = cache_state(e.headers)
    except (urllib.error.URLError, OSError) as e:
        print(f"ERROR: {a.url}: {type(e).__name__}: {e}", file=sys.stderr)
        # **A failure that leaves no record is the one that gets misread.** A
        # sweep wrote `code: null` twenty-two times on 2026-09-07 and threw the
        # exception away; nothing could then say whether the host had refused,
        # timed out or reset. #179.
        if a.out:
            # **What it tried to send, on the record that has no answer.** The
            # frame is already `attempted_at`: a DNS failure means nothing
            # reached the wire, and the honest reading of `sent_*` here is
            # «what was handed to the transport».
            transport_failure(a.out, url=a.url, error=e, agent=UA, **sent)
        return EXIT_HTTP

    if status != 200 and not a.allow_refusal:
        # **Not saved, and said out loud.** The failure this prevents is the
        # opposite one: saving it and calling it a body.
        print(f"ERROR: {a.url}: HTTP {status}, {len(body)} bytes not saved. "
              f"**A readable body is not an answer — the code decides.** Pass "
              f"--allow-refusal to keep it; its status travels in the record.",
              file=sys.stderr)
        # **The refusal is recorded even though the body is not kept.** This
        # returned here, before any write, and an audit of seventy records
        # found seventy 200s and not one refusal — *the measurement that
        # closes a board was the only one leaving no trace.* A 200 can be
        # re-checked because its body is there; a refusal is taken once.
        body, undone = decoded(body, enc)
        record(a.out, body, url=a.url, status=status, agent=UA,
               final_url=(landed if landed and landed != a.url else None),
               content_encoding=undone,
               crawl_delay_s=delay,
               # **Who answered, not only that we were refused.** Without
               # these the record can say *the same 25-byte body* and no more,
               # and 25 bytes of a standard sentence is expected to be shared.
               vendor=heads, cache=cache, **sent)
        return EXIT_HTTP

    # **The rate a measurement was taken at belongs in the record.** It was
    # announced on stderr and lost, and it is a fact about our own conduct
    # rather than about the body: a later reader could not tell whether a
    # host's `Crawl-delay` had been honoured. `None` when the host sets none —
    # which is a different fact from "we did not look".
    # **Where the body actually came from, when that is not where it was
    # asked for.** `iqjscout.com` redirects to `yadanoo.com`, and a guard that
    # concluded on the second while being named for the first said so nowhere.
    # A record that keeps only the requested URL cannot answer *which host is
    # this body's* — the question the whole record exists for.
    wire = len(body)
    body, undone = decoded(body, enc)
    rec = save(a.out, body, url=a.url, status=status, agent=UA,
               crawl_delay_s=delay, vendor=heads, cache=cache,
               final_url=(landed if landed and landed != a.url else None),
               content_encoding=undone,
               encoded_bytes=(wire if undone else None), **sent)
    # **The method is in the line when it is not a GET**, and so is the shape
    # of what went out — because a reader of this line is deciding whether the
    # measurement is reproducible, and a POST is not reproducible from its URL.
    how = ""
    if a.method != "GET":
        how = (f", {a.method} of {sent.get('sent_bytes', 0)} bytes"
               f"{' in ' + ', '.join(sent['sent_fields']) if sent.get('sent_fields') else ''}"
               f" (values not recorded)")
    print(f"[fetch-body] {a.out} — HTTP {rec['status']}, {rec['bytes']} bytes, "
          f"md5 {rec['md5'][:12]}, as {shown_token()}{how}, "
          f"{rec['fetched_at']}", file=sys.stderr)
    if a.json:
        print(json.dumps(rec, ensure_ascii=False, sort_keys=True))
    else:
        print(a.out)
    return 0 if status == 200 else EXIT_HTTP


if __name__ == "__main__":
    sys.exit(main())
