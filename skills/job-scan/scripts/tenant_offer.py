#!/usr/bin/env python3
"""An ad points at an ATS the user already sweeps — under a tenant they never
configured. Read it off the URL and offer it.

**Issue #83.** A HiringCafe card carried

    apply_url = https://jobs.smartrecruiters.com/Evooq/744000146883069-…

`smartrecruiters` was **already enabled** in that config, with three tenants.
`Evooq` was not one of them. The provider is in the host, the tenant is the
first path segment, **and nothing read either** — the deduction was made by
hand and the line typed into the config.

A second case the same day, on a different board and a different provider:
SICPA on jobup, `jobs.sicpa.com`, a SuccessFactors tenant, while
`successfactors` was enabled for another host entirely.

WHY READING IT BEATS GUESSING IT. `shared/boards/smartrecruiters.md` records
that **a wrong tenant answers 200 with zero ads**. So a tenant cannot be
guessed and confirmed by probing — the only safe way to add one is **to have
seen it on a real advert**, which is exactly what this produces. The
repository's own warning, turned into the feature.

FOLLOW THE REDIRECTS BEFORE READING THE HOST. jobup publishes SICPA's
`externalUrl` as `sicpa.contactrh.com`, which is **a 302 with a zero-byte body**
to `career012.successfactors.eu` and then to `jobs.sicpa.com`. An
implementation that reads the provider off the URL as published concludes
*"contactrh, unknown provider"* and misses a perfectly identifiable tenant.
`jobs-ch.md` already listed `contactrh.com` among the hosts it sees — without
saying it was a redirector.

WHAT THIS NEVER DOES:

- **It never writes the config.** It prints what it saw and what would be
  added. The file is the user's, and the offer rides in a question already
  being asked — the same constraint as issue #80.
- **It never offers a tenant it has not confirmed.** A provider whose wrong
  tenants answer 200-and-empty makes an unverified offer worse than silence.
- **It never guesses a provider.** A host it does not recognise is reported as
  `unknown` with the host named, not silently dropped: a URL nobody could read
  is a fact worth seeing.

    tenant_offer.py read --url <apply_url> [--no-follow]
    tenant_offer.py scan --urls urls.txt --config ~/…/config.yml
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dormant import read_boards            # noqa: E402  the config parser

from _robots import allowed as robots_allowed, full_path
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target
from _decode import decode_body
DEFAULT_CONFIG = os.path.join(
    os.environ.get("JOB_HUNT_HOME",
                   os.path.expanduser("~/Documents/job_applications")),
    "config.yml")

# host suffix -> (board name in config.yml, where the tenant lives)
#
# `path` means the first path segment; `host` means the hostname itself is the
# tenant, which is how the config names them for those boards. Only shapes this
# repository has an adapter for are listed: a provider nobody can sweep is not
# worth offering.
SHAPES = (
    ("jobs.smartrecruiters.com", "smartrecruiters", "path"),
    ("careers.smartrecruiters.com", "smartrecruiters", "path"),
    ("boards.greenhouse.io", "greenhouse", "path"),
    ("job-boards.greenhouse.io", "greenhouse", "path"),
    ("jobs.lever.co", "lever", "path"),
    ("jobs.eu.lever.co", "lever", "path"),
    ("jobs.ashbyhq.com", "ashby", "path"),
    ("apply.workable.com", "workable", "path"),
    ("join.com", "join", "path"),
    (".teamtailor.com", "teamtailor", "subdomain"),
    (".recruitee.com", "recruitee", "subdomain"),
    (".taleez.com", "taleez", "subdomain"),
    (".jobs.personio.com", "personio", "subdomain"),
    (".jobs.personio.de", "personio", "subdomain"),
    (".myworkdayjobs.com", "workday", "host"),
    (".umantis.com", "umantis", "host"),
    ("icims.com", "icims", "host"),
    ("successfactors.eu", "successfactors", "host"),
    ("successfactors.com", "successfactors", "host"),
)
# Hosts that are known to be a hop and never the destination. Named so a
# reader knows the redirect was expected rather than incidental.
REDIRECTORS = ("contactrh.com", "career012.successfactors.eu")

# **SuccessFactors' CLASSIC format, #2761.** `career0NN.successfactors.eu|.com` is a host SHARED
# by every customer of one data centre; the customer is the `company=` parameter
# (`/career?career_ns=job_listing&company=banquepict&career_job_req_id=125604`, a Banque Pictet ad,
# 22.12.2026). Read as a per-tenant host it made the SHARED host a tenant, and `scan` offered it
# (`tenant-missing`, `offer: true`). And no route reads it: `career012.successfactors.eu/robots.txt`,
# read 2026-12-23 11:33:50Z, is `User-agent: *` / `Disallow: /` / `Disallow: /*company` / `Allow: /login`.
SHARED_SF = re.compile(r"^career\d+\.successfactors\.(?:eu|com)$")


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[tenant] {msg}", file=sys.stderr)


def final_url(url, follow=True):
    """The URL after redirects, and every hop on the way.

    A zero-byte 302 is a real answer here, so the body is never read — only
    where it went.
    """
    hops = [url]
    if not follow:
        return url, hops
    seen = set()
    current = url
    for _ in range(8):
        if current in seen:
            break
        seen.add(current)
        # **A HEAD is a request.** This script was one of ten that never
        # mentioned `robots` (#100), and the assumption that grouped it with
        # the ledger tools was wrong: it follows up to eight redirects with
        # HEAD, reading no body but touching every hop.
        #
        # The tempting exemption is that it retrieves no content and follows a
        # link the user supplied — the `Claude-User` class. **`www.linkedin.com`
        # refutes it**: that file names `Claude-User` and closes everything to
        # it, which is an operator using these rules to govern exactly this
        # kind of access. Being user-directed is not an exemption; it is a
        # class operators address. So this asks, per host and per path.
        parts = urllib.parse.urlsplit(current)
        gate = robots_allowed(parts.netloc, full_path(parts))
        if gate["allowed"] is not True:
            note(f"stopping at {current} — {gate['reason']} **No HEAD was "
                 f"sent to this hop.** The chain so far is reported; the "
                 f"provider behind this URL is not identified, which is not "
                 f"the same as there being none.")
            break
        req = urllib.request.Request(current, headers={"User-Agent": UA},
                                     method="HEAD")
        try:
            with _gated.urlopen(req, timeout=20) as r:
                landed = r.geturl()
        except urllib.error.HTTPError as e:
            landed = e.geturl() if hasattr(e, "geturl") else current
        except (urllib.error.URLError, OSError, ValueError):
            # Unreachable is not "unknown provider": say which URL stopped us.
            note(f"could not follow {current} — reading the host as published")
            break
        if landed == current:
            break
        hops.append(landed)
        current = landed
    return current, hops


def identify(url):
    """`{provider, tenant}` from a URL, or a named `unknown`."""
    p = urllib.parse.urlparse(url)
    host = (p.hostname or "").lower()
    segs = [s for s in p.path.split("/") if s]
    for suffix, board, where in SHAPES:
        if not (host == suffix.lstrip(".") or host.endswith(suffix)):
            continue
        if where == "path":
            tenant = segs[0] if segs else None
        elif where == "subdomain":
            tenant = host[: -len(suffix)] if host.endswith(suffix) else None
        else:
            tenant = host
        if board == "successfactors" and SHARED_SF.match(host):
            company = (urllib.parse.parse_qs(p.query).get("company") or [None])[0]
            return {"provider": board, "tenant": None, "host": host, "company": company,
                    "redirector": host.endswith(REDIRECTORS),
                    "tenant_unresolved": (
                        f"{host} is SuccessFactors' CLASSIC format, a host shared by a whole data centre: "
                        f"it is nobody's tenant. "
                        + (f"The customer is company={company!r}. " if company else "The URL names no company=. ")
                        + "career012.successfactors.eu's rules refuse /*company to every agent (read "
                        "2026-12-23; other data centres not read), and no route of successfactors.py reads "
                        "this format. Only the employer's own career site (RMK, e.g. "
                        "jobs.<employer>) can be a tenant, and only if it was seen on a real ad (#2761).")}
        return {"provider": board, "tenant": tenant, "host": host,
                "redirector": host.endswith(REDIRECTORS)}
    return {"provider": None, "tenant": None, "host": host,
            "redirector": any(host.endswith(r) for r in REDIRECTORS)}


BOARD_RE = re.compile(r"^  ([A-Za-z0-9_.-]+):\s*$")


def employers_of(cfg_path):
    """The `employers:` list under each board, in both shapes it is written.

    `dormant.py`'s parser deliberately skips nested lists — it reads flat
    dormancy keys — so this reads the one nested key that matters here:

        employers: ["nexthink", "swissquote"]        inline
        employers:                                    block, of maps
          - host: "logitech.wd5.myworkdayjobs.com"

    **A tenant already configured must never be offered again**, and that is
    the only thing this is for.
    """
    out, board, emp = {}, None, None
    with open(cfg_path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    for raw in lines:
        m = BOARD_RE.match(raw)
        if m:
            board, emp = m.group(1), None
            continue
        if board is None or (raw.strip() and not raw.startswith("  ")):
            if raw.strip() and not raw.startswith(" "):
                board = None
            continue
        # **UN COMMENTAIRE DE FIN DE LIGNE FAISAIT DISPARAITRE LA FAMILLE ENTIERE —
        # mesure le 09.10.2026 sur la config du proprietaire.** `greenhouse` et `ashby`
        # portent leur justification en bout de ligne (`# proton ajoute le 2026-09-17`),
        # et `\]\s*$` ne peut alors pas atteindre la fin : la correspondance ECHOUE
        # ENTIEREMENT, donc les 5 locataires de ces deux familles etaient rendus comme
        # ABSENTS. **Et la consequence est visible par l utilisateur : `scan` proposait
        # d ajouter un locataire DEJA configure.** C est le miroir du defaut inverse —
        # un motif a jetons nus qui INGERE le commentaire sur-compte ; un motif ANCRE
        # devant un terminateur exige OMET, et une omission ne s annonce pas.
        m = re.match(r"\s+employers:\s*\[(.*?)\]\s*(?:#.*)?$", raw)
        if m:
            out.setdefault(board, set()).update(
                v.strip().strip('"\'') for v in m.group(1).split(",") if v.strip())
            continue
        # **LA FORME EN BLOC DOIT ETRE BORNEE A LA CLE `employers:` — SANS CA ELLE LIT
        # LA LISTE DE BLOCAGE DU PROPRIETAIRE COMME DES EMPLOYEURS. Mesure du
        # 09.10.2026 : sur sa config, cette fonction rendait DIX familles au lieu de
        # sept — dont une liste d agences qu il REFUSE et une liste de lieux de
        # recherche.** *Les deux motifs ci-dessous matchaient n importe quel `- valeur`
        # sous n importe quel board. Une liste de REFUS lue comme une liste
        # d EMPLOYEURS inverse sa decision, et `scan` jugeait ces noms « deja
        # configures ».* **Un nom de cle se lit comme une nature et il ne l est pas :
        # ce qui decide est le BLOC dans lequel la ligne se trouve.**
        m = re.match(r"(\s+)employers:\s*$", raw)
        if m:
            emp = len(m.group(1))
            continue
        if emp is not None:
            # on SORT du bloc des que la ligne n est pas un element de liste plus
            # indente que la cle — une cle soeur, ou un retour au niveau du board
            ind = len(raw) - len(raw.lstrip())
            if raw.strip() and not raw.lstrip().startswith(("-", "#")) and ind <= emp:
                emp = None
        if emp is None:
            continue
        m = re.match(r"\s+-\s+host:\s*\"?([^\"\s]+)\"?\s*$", raw)
        if m and board:
            out.setdefault(board, set()).add(m.group(1))
            continue
        m = re.match(r"\s+-\s+\"?([A-Za-z0-9_.-]+)\"?\s*$", raw)
        if m and board:
            out.setdefault(board, set()).add(m.group(1))
    return out


def configured(cfg_path):
    """What the user's config already sweeps: enabled state and tenants."""
    if not os.path.exists(cfg_path):
        return None
    boards = read_boards(cfg_path)
    tenants = employers_of(cfg_path)
    out = {}
    for name, row in boards.items():
        enabled = str(row.get("enabled", "")).strip().lower() in ("true", "yes")
        out[name] = {"enabled": enabled,
                     "tenants": {t.lower() for t in tenants.get(name, ())}}
    return out


def identify_chain(hops):
    """The first hop that names a provider — not the first URL, not the last.

    **Both ends of a redirect chain lie, and in opposite directions.** Measured
    2026-09-02:

        sicpa.contactrh.com  ->  …successfactors.eu  ->  jobs.sicpa.com
            the published host is a redirector: reading it says "unknown"

        boards.greenhouse.io/elastic  ->  job-boards.greenhouse.io/elastic
                                      ->  jobs.elastic.co/
            the final host is the employer's own vanity domain: reading it
            also says "unknown", and the provider was visible at hop two

    So neither "read what was published" nor "read where it ended" is right.
    Walk the chain and take the first hop that identifies.
    """
    for url in hops:
        row = identify(url)
        if row["provider"]:
            row["identified_at"] = url
            return row
    row = identify(hops[-1])
    row["identified_at"] = None
    return row


# **Teamtailor on an employer's own domain, #2433.** `emploi.evam.ch` is a
# Teamtailor career site: measured 2026-12-18 on its `/jobs` (148 669 bytes),
# `teamtailor-cdn.com` 10 times (images, assets-aws, fonts) and NO
# `<tenant>.teamtailor.com` link -- only `app.` and `www.`, the platform's
# own. The CDN is the fingerprint. The tenant is the subdomain
# (`shared/boards/teamtailor.md`: the vanity host is a stale mirror and is
# never what the adapter reads), so it is named only when the page shows it.
TT_FINGERPRINT = "teamtailor-cdn.com"
TT_TENANT_RE = re.compile(r"https?://([a-z0-9][a-z0-9-]*)\.teamtailor\.com",
                          re.I)
TT_PLATFORM = frozenset(("app", "www"))   # seen on evam, never a tenant
TT_READ_MAX = 2_000_000


def teamtailor_in(body):
    """`(is_teamtailor, tenant_or_None)` from a page body.

    A tenant is named only when exactly ONE non-platform subdomain appears:
    two would be a guess between them, and a wrong tenant is not an error the
    adapter would raise.
    """
    if TT_FINGERPRINT not in body:
        return False, None
    seen = {m.lower() for m in TT_TENANT_RE.findall(body)} - TT_PLATFORM
    return True, (seen.pop() if len(seen) == 1 else None)


def probe_teamtailor(url):
    """One GET of the page the chain landed on, under the host's rules."""
    parts = urllib.parse.urlsplit(url)
    gate = robots_allowed(parts.netloc, full_path(parts))
    if gate["allowed"] is not True:
        note(f"teamtailor probe not sent to {url} — {gate['reason']}")
        return None
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with _gated.urlopen(req, timeout=20) as r:
            body = decode_body(r.read(TT_READ_MAX),
                               getattr(r, "headers", None))[0]
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"[tenant-offer] the teamtailor probe could not read {url} "
              f"({exc}) — **treated as 'not identified', which is weaker "
              f"than 'not Teamtailor'.**", file=sys.stderr)
        return None
    is_tt, tenant = teamtailor_in(body)
    if not is_tt:
        return None
    host = (parts.hostname or "").lower()
    row = {"provider": "teamtailor", "tenant": tenant, "host": host,
           "redirector": False, "probed": "page fingerprint " + TT_FINGERPRINT}
    if tenant is None:
        row["tenant_unresolved"] = (
            f"{host!r} serves Teamtailor's assets but names no "
            f"<tenant>.teamtailor.com. The adapter reads that subdomain, never "
            f"the employer's own domain (a stale mirror, teamtailor.md), so no "
            f"tenant is offered: find the employer's teamtailor.com address "
            f"before adding one.")
    return row


def probe(host, url=None):
    """Ask a host what it is, for providers a hostname cannot reveal: a
    SuccessFactors locale first, then a Teamtailor fingerprint on the page the
    chain landed on (#2433)."""
    hit = probe_successfactors(host)
    if hit or not url:
        return hit
    return probe_teamtailor(url)


def probe_successfactors(host):
    """Ask a host whether it is a SuccessFactors tenant.

    **A SuccessFactors tenant usually lives on the employer's own domain** —
    `jobs.sicpa.com` contains nothing to match on, and it is exactly the case
    issue #83 was opened about. The adapter already has the test:
    `successfactors.py locale --host` answers `{"locale": "en_GB"}` on a real
    tenant. One request, and only when no hop identified anything.
    """
    import subprocess
    script = os.path.join(HERE, "successfactors.py")
    try:
        out = subprocess.run([sys.executable, script, "locale", "--host", host],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"[tenant-offer] the successfactors probe could not be run "
              f"({exc}) — **that is not the same as this host not being a "
              f"SuccessFactors tenant**, and nothing here can tell them "
              f"apart.", file=sys.stderr)
        return None
    _gated.relay(out.stderr)
    # **A probe that failed and a probe that found nothing both return None
    # here**, because this is one hop among several and it must not stop the
    # others. So the difference is said aloud rather than folded away:
    # `subprocess.run` does not raise on a non-zero exit, and an empty stdout
    # parses to "no locale" perfectly well. Issue #123.
    if out.returncode != 0:
        print(f"[tenant-offer] the successfactors probe exited "
              f"{out.returncode} on {host}: "
              f"{(out.stderr or '').strip()[:200]} — **treated as 'not "
              f"identified', which is weaker than 'not a tenant'.**",
              file=sys.stderr)
        return None
    try:
        d = json.loads(out.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    if d.get("locale"):
        return {"provider": "successfactors", "tenant": host, "host": host,
                "redirector": False, "probed": "successfactors.py locale",
                "locale": d["locale"]}
    return None


def cmd_read(a):
    landed, hops = final_url(a.url, follow=not a.no_follow)
    row = identify_chain(hops)
    if row["provider"] is None and a.probe:
        hit = probe(urllib.parse.urlparse(landed).hostname or "", landed)
        if hit:
            hit["identified_at"] = landed
            row = hit
    row["url"] = a.url
    row["resolved_url"] = landed
    row["hops"] = hops if len(hops) > 1 else []
    if row["provider"] is None:
        row["note"] = (
            f"{row['host']!r} matches no ATS shape this repository has an "
            f"adapter for. **Named rather than dropped**: a URL nobody could "
            f"read is a fact worth seeing, and it may be a provider worth an "
            f"adapter.")
    if len(hops) > 1:
        row["note_redirect"] = (
            f"followed {len(hops) - 1} redirect(s) before reading the host — "
            f"the published URL was {urllib.parse.urlparse(a.url).hostname!r}. "
            f"Reading the host as published would have answered "
            f"'unknown provider' for a tenant that is identifiable.")
    print(json.dumps(row, ensure_ascii=False))
    return 0


def cmd_scan(a):
    cfg = configured(a.config)
    if cfg is None:
        die(f"no config at {a.config} — nothing to compare against.")
    urls = [l.strip() for l in open(a.urls, encoding="utf-8") if l.strip()]
    seen = {}
    for u in urls:
        landed, hops = final_url(u, follow=not a.no_follow)
        row = identify_chain(hops)
        if row["provider"] is None and a.probe:
            row = probe(urllib.parse.urlparse(landed).hostname or "",
                        landed) or row
        if not row["provider"]:
            key = ("unknown", row["host"])
        elif not row["tenant"]:
            # **A provider without its tenant is not an unknown provider**
            # (#2433): the row names it and says what is missing.
            key = (row["provider"], None, row["host"])
        else:
            key = (row["provider"], row["tenant"])
        seen.setdefault(key, {"count": 0, "example": u, "resolved": landed,
                              "hops": len(hops) - 1,
                              "why": row.get("tenant_unresolved")})
        seen[key]["count"] += 1
    for key, info in sorted(seen.items(), key=lambda kv: -kv[1]["count"]):
        provider, tenant = key[0], key[1]
        board = cfg.get(provider)
        known = bool(board and tenant
                     and str(tenant).lower() in board["tenants"])
        state = ("no-adapter" if provider == "unknown" else
                 "tenant-unresolved" if tenant is None else
                 "board-not-configured" if board is None else
                 "board-disabled" if not board["enabled"] else
                 "tenant-already-configured" if known else
                 "tenant-missing")
        print(json.dumps({
            "provider": provider, "tenant": tenant, "ads": info["count"],
            "board_state": state, "example": info["example"],
            "resolved": info["resolved"], "redirects": info["hops"],
            # **Never `offer: true` on an unverified tenant.** A wrong
            # SmartRecruiters tenant answers 200 with zero ads, so an offer
            # made without confirming it is worse than saying nothing.
            "offer": state == "tenant-missing",
            "verify_first": (
                "confirm the tenant answers before offering it — on "
                "SmartRecruiters a wrong one returns 200 with an empty list, "
                "which is why a tenant is only ever added from an ad that was "
                "actually seen"
                if state == "tenant-missing" else None),
            **({"host": key[2], "tenant_unresolved": info["why"]}
               if state == "tenant-unresolved" else {}),
        }, ensure_ascii=False))
    note(f"{len(urls)} URL(s) read, {len(seen)} distinct provider/tenant pair(s). "
         f"**Nothing was written**: adding a tenant is the user's line in their "
         f"own config, offered in a question they are already answering.")
    return 0


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="one apply URL -> provider and tenant")
    r.add_argument("--url", required=True)
    r.add_argument("--no-follow", action="store_true", dest="no_follow",
                   help="read the host as published. **Shows the trap**: "
                        "a redirector reads as an unknown provider")
    r.add_argument("--probe", action="store_true",
                   help="when no hop names a provider, ask the host itself. "
                        "One extra request, and the only way to see a "
                        "SuccessFactors tenant or a Teamtailor site on the "
                        "employer's own domain")
    r.set_defaults(func=cmd_read)

    s = sub.add_parser("scan", help="a run's apply URLs against the config")
    s.add_argument("--urls", required=True, help="one URL per line")
    s.add_argument("--config", default=DEFAULT_CONFIG)
    s.add_argument("--no-follow", action="store_true", dest="no_follow")
    s.add_argument("--probe", action="store_true",
                   help="ask a host that no hop identified — one extra request "
                        "each, and it is what finds a SuccessFactors tenant or "
                        "a Teamtailor site on an employer's own domain")
    s.set_defaults(func=cmd_scan)
    a = p.parse_args()
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
