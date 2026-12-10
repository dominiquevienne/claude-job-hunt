#!/usr/bin/env python3
"""Refusals written as COMMENTS in the `robots.txt` of the hosts we already serve (#2263).

    bin/robots-notices.py -o FILE [--workers 8] [--offline]

`_robots` reads directives and never comments. On 2026-12-10 FINN.no and academics.de forbade automated access
in a comment while every directive let us through. This survey reads the comments and changes nothing: no verdict,
no card. What a sentence in prose means for a delivered board is the owner's decision.

**The hosts** are those of every card that names a script or declares `route: browser`; a card whose route is
`none` is not delivered and is left out. **One request per host, for `robots.txt` only**, through `_robots`
(identity, retries, the 24-hour memory); a copy read in the last 24 hours is reused and not asked again.
`--offline` asks nothing and reads those copies alone.

**The match is wide and proves nothing.** A comment is kept when one sentence of it names automated access AND
forbids or conditions it, in any of the languages below. Each candidate is then read by eye: a licence banner or a
generator's default text is not a refusal. Cloudflare's managed «content signals» text, which many sites share, is
removed first and counted apart.

The result is one JSON object per host: `host`, `cards`, `state`, `read_at`, `from_memory`, `managed`, `comments`
(how many comment lines remain) and `candidates`.
"""

import argparse
import concurrent.futures
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "job-scan", "scripts"))
import _cards   # noqa: E402
import _robots  # noqa: E402

# Who is spoken to: automated access, under the names publishers give it.
MEANS = re.compile(
    r"robot|\bbots?\b|crawl|spider|spidr|scrap|harvest|automat|autom[aá]t|\bmining\b|\btdm\b|\bai\b|\bllms?\b|machine|"
    r"artificial|indexing|indeksering|roboter|kravl|extra(?:ct|cc|ç)|aspira|moissonn|робот|автомат|парс|краул|爬|自动|自動|クロール|로봇|크롤",
    re.I)
# What is said to it: a prohibition, or a permission to be asked for.
FORBIDS = re.compile(
    r"prohibit|forbid|not (?:be )?(?:allow|permit|authori[sz])|\bmust not\b|\bmay not\b|do not (?:crawl|scrape|use|index|access)|don't (?:crawl|scrape)|"
    r"unauthori[sz]ed|(?:without|unless|only with|require\w*|obtain|request|apply for|need)\b[^.]{0,60}\b(?:permission|consent|authori[sz]ation|agreement)|"
    r"please (?:e-?mail|contact|write)|reserve[sd]? (?:the|its|all) right|opt(?:s|ed)?[ -]out|not granted|is denied|against (?:our|the) terms|violat|"
    r"verboten|untersag|unzul[aä]ssig|nicht (?:gestattet|erlaubt|zul[aä]ssig)|ohne [^.]{0,60}(?:genehmigung|zustimmung|einwilligung|erlaubnis)|vorbehalten|"
    r"interdi|non autoris|sans [^.]{0,60}(?:autorisation|accord|consentement)|prohibid|no (?:est[aá] )?permit|sin [^.]{0,60}(?:autorizaci|permiso|consentimiento)|"
    r"proibid|n[aã]o (?:é )?(?:permitid|autorizad)|sem [^.]{0,60}(?:autoriza|permiss|consentimento)|vietat|non (?:è )?consentit|senza [^.]{0,60}(?:autorizzazione|consenso)|"
    r"niet toegestaan|verboden|zonder [^.]{0,60}toestemming|ikke (?:tillat|tilladt)|f[oö]rbju|forbud|uten [^.]{0,60}(?:samtykke|tillatelse)|utan [^.]{0,60}tillst[aå]nd|"
    r"kielletty|ilman [^.]{0,60}lupaa|zabron|zakaz|bez [^.]{0,60}(?:zgody|souhlasu|s[uú]hlasu|dozvole)|tilos|interzis|yasak|запре|без [^.]{0,60}(?:согласи|разрешени|дозвол)|заборон|"
    r"απαγορ|禁止|未经|不得|許可なく|금지|ممنوع|يحظر|אסור", re.I)
MANAGED = re.compile(r"(?is)#\s*As a condition of accessing this website, you agree to abide by the following.*?"
                     r"DIRECTIVE 2019/790[^\n]*(?:\n#[^\n]*)*|#\s*BEGIN Cloudflare Managed content[^\n]*|#\s*END Cloudflare Managed content[^\n]*")


def hosts_of(boards):
    """host -> the delivered cards that declare it, and the declared names that are not hosts."""
    out, odd = {}, set()
    for path in sorted(glob.glob(os.path.join(boards, "*.md"))):
        with open(path, encoding="utf-8") as fh:
            d = _cards.declarations(fh.read())
        route = re.match(r"\w*", d.get("route", "")).group(0)
        script = d.get("script", "").strip().lower()
        if route == "none" or not (script and script not in _cards.NO_SCRIPT or route == "browser"):
            continue
        for h in re.split(r"[,\s]+", d.get("hosts", "").split("·")[0].replace("`", "").strip()):
            if re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z0-9-]+", h):
                out.setdefault(h, []).append(os.path.basename(path))
            elif h:
                odd.add(h)
    return out, odd


def comments(body):
    """(the comment text, one entry per run of comment lines; whether the managed block was there)."""
    rest, n = MANAGED.subn("", body)
    runs, run = [], []
    for line in rest.splitlines() + [""]:
        m = re.match(r"\s*﻿?\s*#+\s?(.*)", line)
        if m:
            run.append(m.group(1).strip())
        else:
            # a comment after a directive is a comment too
            t = re.match(r"[^#]*\s#\s*(.+)", line)
            if run:
                runs.append(run)
                run = []
            if t:
                runs.append([t.group(1).strip()])
    return runs, bool(n)


def candidates(body):
    """Every run of comments where one sentence both names automated access and forbids or conditions it."""
    out = []
    for run in comments(body)[0]:
        whole = re.sub(r"\s+", " ", " ".join(run)).strip()
        if any(MEANS.search(s) and FORBIDS.search(s) for s in re.split(r"(?<=[.!?。])\s+", whole)):
            out.append(whole)
    return out


def read(host, offline=False):
    """The host's file: the copy of the last 24 hours, else one read."""
    kept = _robots._recall(host)
    if kept:
        return dict(kept[0], from_memory=True)
    return {"state": "not asked"} if offline else dict(_robots._fetch(host), from_memory=False)


def survey(host, cards, offline=False):
    got = read(host, offline)
    body = got.get("body") if got.get("state") == "read" else ""
    runs, managed = comments(body or "")
    return {"host": host, "cards": cards, "state": got.get("state"), "kind": got.get("kind"), "final": got.get("final"),
            "read_at": got.get("read_at"), "from_memory": got.get("from_memory"), "managed": managed,
            "comments": sum(map(len, runs)), "candidates": candidates(body or "")}


def main(argv=None):
    p = argparse.ArgumentParser(description="Refusals written as comments in the robots.txt of the hosts we serve.")
    p.add_argument("-o", "--out", required=True, help="one JSON object per host")
    p.add_argument("--workers", type=int, default=8, help="hosts read side by side; never two requests at once on one host")
    p.add_argument("--offline", action="store_true", help="read the copies of the last 24 hours only, ask nothing")
    a = p.parse_args(argv)
    hosts, odd = hosts_of(os.path.join(ROOT, "shared", "boards"))
    with concurrent.futures.ThreadPoolExecutor(a.workers) as pool, open(a.out, "w", encoding="utf-8") as fh:
        rows = []
        for row in pool.map(lambda h: survey(h, hosts[h], a.offline), sorted(hosts)):
            rows.append(row)
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
    states = {}
    for r in rows:
        states[r["state"]] = states.get(r["state"], 0) + 1
    print(f"{len(rows)} host(s) of the delivered cards: " + ", ".join(f"{n} {s}" for s, n in sorted(states.items(), key=lambda x: -x[1]))
          + f"; {sum(bool(r['from_memory']) for r in rows)} from a copy of the last 24 hours. "
          f"{sum(r['managed'] for r in rows)} carry Cloudflare's managed text; {sum(bool(r['comments']) for r in rows)} have other comments; "
          f"{sum(bool(r['candidates']) for r in rows)} host(s) hold a candidate, to be read by eye."
          + (f" Declared names that are not hosts: {', '.join(sorted(odd))}." if odd else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
