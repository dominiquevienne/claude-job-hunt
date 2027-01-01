#!/usr/bin/env python3
"""Read a board card's declarations — **once, and the same way everywhere.**

    from _cards import declarations, card_script, same_postings

A card in `shared/boards/` opens with HTML comments that declare facts about
the board: which hosts it covers, which script drives it, what was measured,
which other card shares its platform. **Those declarations had no reader.**
Every consumer wrote its own regular expression, and they disagreed.

WHY THIS MODULE EXISTS RATHER THAN A NEW KEY — #159

The issue proposed adding a `driver:` key to say what `script:` was being asked
to say. **The measurement pointed the other way.** Seven cards declare
`script: none`; six places read the key, in **two different shapes**:

    re.search(r"<!--\\s*script:\\s*([a-z0-9_]+\\.py)\\s*-->", …)   skips `none`
    re.search(r"<!--\\s*script:\\s*([^\\s>]+)", …)                 captures "none"

The first is **right by accident** — `none` has no `.py`, so it fails to match
and the caller sees nothing, which happens to be correct. The second carries
the string `"none"` onward as if it were a filename. *A second key would have
to be kept in step with a first key that is already read six ways.*

**So: no new key. One reader, and the existing guard becomes the rule instead
of an exception repaired afterwards.**

WHAT `same-postings:` IS FOR, AND WHY IT WAS INERT — #170

`jobup.md` and `jobs-ch.md` both declare:

    <!-- same-postings: … · the same posting UUID appears on both -->

**Nothing consumed it.** One test checked the line was well formed; no code
ever asked it a question. So `job-scan` step 3 compared **whole ledger ids** —
`jobup:<uuid>` against `jobs-ch:<uuid>` — found them different, and let the
advertisement through. Seven passed in one morning, **one of them the twin of a
row already at status `applied`**.

The declaration was written, guarded for shape, and never read: a step wired
end to end that nobody walks. This module is the reader.
"""

import datetime
import os
import re

# **A card's declarations, whatever the key.** One pattern, so a new key is
# readable the day it is written rather than the day somebody adds a regex.
_DECL = re.compile(r"<!--\s*([a-z][a-z0-9-]*)\s*:\s*(.*?)\s*-->", re.S)

# The words a card uses to say *there is no script, and that is the finding*.
# `chile-public-sector.md`: "This card declares no adapter, and that is the
# finding, not an omission."
NO_SCRIPT = ("none", "-", "—", "n/a")


def declarations(src):
    """Every `<!-- key: value -->` in the card, first occurrence wins.

    First wins because a card's declarations sit in its head; a later comment
    in prose is illustration, not declaration.
    """
    out = {}
    for key, value in _DECL.findall(src or ""):
        out.setdefault(key, " ".join(value.split()))
    return out


# #3016: a card with several countries and one count in `route:` gave every country
# page that one total (Tanqeeb: 20 495 on five pages, Iraq's own 1 964). `counts:`
# splits it, one figure per country, each the same measure as the route's count:
#   <!-- counts: PS 1135 · OM 6250 · IQ 1964 · 2027-01-01 -->
#   <!-- counts: ZA 4857 (2026-12-21) · BW 3 · LS 2 · NA 9 · 2026-12-23 -->
#   <!-- counts: not measured per country · 2026-11-14 -->
# The last field dates the line; a pair measured another day carries its own date.
# A country of `countries:` that the line does not name was not measured alone,
# and nothing is to be shown for it as its own.
COUNTS_NONE = "not measured per country"
_COUNT_PAIR = re.compile(r"([A-Z]{2,3}) (0|[1-9][0-9]{0,8})(?: \((\d{4}-\d{2}-\d{2})\))?")
_ISO_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def _day(s):
    if not _ISO_DAY.fullmatch(s or ""):
        raise ValueError(f"not a date YYYY-MM-DD: {s!r}")
    datetime.date.fromisoformat(s)
    return s


def country_counts(src):
    """`{country: (count, date)}` from the card's `counts:` line (#3016).

    `{}` when it says «not measured per country», `None` when the card has no such
    line. **`ValueError` when the line does not read** — a count nobody can parse
    is not a count, and it must not fall back to the route's total.
    """
    said = declarations(src).get("counts")
    if said is None:
        return None
    fields = [f.strip() for f in said.split("·")]
    if len(fields) < 2:
        raise ValueError(f"`counts:` ends with its date: {said[:80]!r}")
    day = _day(fields[-1])
    body = fields[:-1]
    if body == [COUNTS_NONE]:
        return {}
    out = {}
    for f in body:
        m = _COUNT_PAIR.fullmatch(f)
        if not m:
            raise ValueError(f"`counts:` holds {f!r}, not `<country> <count>` or `<country> <count> (YYYY-MM-DD)`")
        if m.group(1) in out:
            raise ValueError(f"`counts:` names {m.group(1)} twice")
        out[m.group(1)] = (int(m.group(2)), _day(m.group(3)) if m.group(3) else day)
    return out


def card_script(src):
    """The script that drives this card, or `None` when it declares none.

    **`None` and `"none"` are different answers and one of them is a bug.**
    Returns the bare filename — `jobup.py` — never a path, and never the word.
    """
    value = declarations(src).get("script", "").strip()
    if not value or value.lower() in NO_SCRIPT:
        return None
    return value


def same_postings(src):
    """The card names that share this board's posting identifiers.

    **Renamed from `shares_platform` / `shares-platform:` on 2026-09-08.** The
    old name read as *«the same platform software»*; the key asserts *«the same
    advertisement identifier appears on both»*. **Two sessions filled it wrongly
    within two days** — one for two hosts sharing a template with different id
    spaces, one for two hosts sharing an operator across different countries —
    and in both cases the name is what invited the writing.

    Returns bare card names without the `.md` — `["jobs-ch"]` — because that
    name is also the ledger prefix the adapter writes. **That correspondence is
    a convention, so it is asserted in the suite rather than assumed here.**
    """
    value = declarations(src).get("same-postings", "")
    names = []
    for chunk in re.split(r"[·,]", value):
        m = re.match(r"\s*([a-z0-9][a-z0-9._-]*\.md)\b", chunk)
        if m:
            names.append(m.group(1)[:-3])
    return names


def host_forms(src):
    """The hostname shapes a card's script actually reaches.

    `hosts:` names the board; **the script often reaches something else** —
    `ashby.md` declared `jobs.ashbyhq.com` while `ats.py` fetched
    `api.ashbyhq.com`, and one permits where the other refuses. An audit that
    read `hosts:` and asked the guard came back green about a host nobody
    fetches (#175).

    Three grammars, and they are checked differently:

        api.lever.co                  a literal — must appear in the source
        {tenant}.recruitee.com        a template — its suffix must appear
        {host}                        the caller supplies it — nothing to
                                      match, so the card's `-basis` line has
                                      to cite the code instead

    Returns the forms as written, in order. **A card may declare several**:
    `lever` reaches two disjoint hosts, US and EU, and a tenant lives on
    exactly one of them; `flatchr` reaches a fixed host **and** a tenant
    template.
    """
    value = declarations(src).get("host-forms", "")
    return [f.strip() for f in value.split(",") if f.strip()]


def form_suffix(form):
    """What of a form can be matched against source, or `None`.

    `{tenant}.recruitee.com` -> `.recruitee.com`; `api.lever.co` -> itself;
    `{host}` -> `None`, because there is nothing in it that the code could
    contain. **`None` is not a pass**: the caller must then check the basis.
    """
    if "{" not in form:
        return form
    tail = form[form.rindex("}") + 1:].strip()
    return tail or None


CITATION = re.compile(r"\b([a-z0-9_]+\.py):(\d+)\b")


def basis_citations(src, key="host-forms-basis"):
    """`[(file, line)]` cited by a `-basis` line, as written.

    A basis that cites a line is checkable; one that does not is prose. This
    repository has shipped four dead citations at once, so the numbers are
    read rather than trusted.
    """
    value = declarations(src).get(key, "")
    return [(f, int(n)) for f, n in CITATION.findall(value)]


def platform_siblings(boards_dir):
    """`{prefix: [sibling prefixes]}` for every card that declares a sharing.

    Read from the cards rather than hard-coded: a third brand joining the
    platform is covered by its card, not by remembering to edit a list.
    """
    out = {}
    for name in sorted(os.listdir(boards_dir)):
        if not name.endswith(".md") or name == "README.md":
            continue
        with open(os.path.join(boards_dir, name), encoding="utf-8") as fh:
            sibs = same_postings(fh.read())
        if sibs:
            out[name[:-3]] = sibs
    return out


# Prefixes whose id carries a segment the board treats case-insensitively.
# `workday:<tenant>:<site>:<req>` — the `site` coordinate is case-insensitive
# at Workday's API and case-preserving in its URL, so the same vacancy arrived
# under `SwisscomExternalCareers` and `swisscomexternalcareers` (#592). The
# writer folds it since 1c8e2f2 (2026-09-02); rows written before keep the
# mixed case, and nothing folded on the reading side until this map.
CASE_FOLDED_SEGMENTS = {"workday": (2,)}


def canonical_id(ledger_id):
    """The comparison form of a ledger id: the segments its board reads
    case-insensitively folded to lower case, everything else as written.

        canonical_id("workday:swisscom:SwisscomExternalCareers:R-1") -> "workday:swisscom:swisscomexternalcareers:R-1"
        canonical_id("jobup:AbC")                                    -> "jobup:AbC"

    **Reader-side, on purpose.** #592: the adapter started folding the site in
    the key it writes, the exclusion set compared ids as strings, and every
    row closed before the change came back as «new» — an id well formed,
    absent from the set, indistinguishable from a first sighting. Folding
    where the comparison happens covers the ledgers already written; no
    migration touches the user's file.
    """
    if not ledger_id or ":" not in ledger_id:
        return ledger_id or ""
    parts = ledger_id.split(":")
    for i in CASE_FOLDED_SEGMENTS.get(parts[0], ()):
        if i < len(parts):
            parts[i] = parts[i].lower()
    return ":".join(parts)


def same_posting_ids(ledger_id, siblings):
    """Every ledger id that would name **this same advertisement** — the
    platform siblings, and each form's canonical (case-folded) shape.

    `siblings` is what `platform_siblings()` returned.

        same_posting_ids("jobup:abc", sibs) -> ["jobs-ch:abc", "jobup:abc"]
        same_posting_ids("workday:t:SiteX:R-1", {}) -> ["workday:t:SiteX:R-1", "workday:t:sitex:R-1"]

    **This is the check step 3 was missing.** Comparing whole ledger ids finds
    `jobup:abc` and `jobs-ch:abc` different, because they are — as strings.
    They are the same posting. And since #592 the same holds inside one
    board: `workday:t:SiteX:R-1` and `workday:t:sitex:R-1` are one vacancy.

    An id with no `:` is returned alone: it is not a namespaced ledger id, and
    guessing a prefix for it would invent an identity.
    """
    if ":" not in (ledger_id or ""):
        return [ledger_id] if ledger_id else []
    prefix, ident = ledger_id.split(":", 1)
    out = {ledger_id}
    for sib in siblings.get(prefix, ()):
        out.add(f"{sib}:{ident}")
    for form in list(out):
        out.add(canonical_id(form))
    return sorted(out)
