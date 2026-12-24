#!/usr/bin/env python3
"""Characters that print as nothing, removed from the text an adapter emits — #2824.

    from _invisible import visible
    title = visible(title)                  # U+200B, U+2060, U+FEFF always; U+200C/U+200D between Latin letters
    name = visible(name, joiners=True)      # and every U+200C/U+200D, for a script where they carry no meaning

**WHY THIS EXISTS.** CaribbeanJobs.com served the title «Accountant» with a U+200B (ZERO WIDTH SPACE) between every pair
of letters (#2821, 2026-12-23, advert 243382): a 20-character string that prints «Accountant» and matches nothing a person
types — not a keyword, not a title already met, not the ledger. Three adapters had met the same characters, each alone,
each with its own set: `gech.py` (U+200B), `successfactors.py` (U+200B, U+FEFF), `mkk_gov_kg.py` (U+200B–U+200D, U+FEFF).

**WHAT IS REMOVED, AND WHAT IS NOT.**

- U+200B ZERO WIDTH SPACE, U+2060 WORD JOINER, U+FEFF ZERO WIDTH NO-BREAK SPACE (a stray byte-order mark): they carry no
  meaning inside a title, in any script, and are always removed.
- U+200C ZERO WIDTH NON-JOINER and U+200D ZERO WIDTH JOINER **do** carry meaning — Persian writes its half-spaces with
  the first, emoji sequences are built with the second. They are removed only **between two Latin letters**, where they
  mean nothing, unless the caller says `joiners=True` for a text in a script where they never do (Cyrillic, #mkk).
- U+00A0 NO-BREAK SPACE is a space, visible as one: it is not touched here.
"""

import re

ALWAYS = re.compile("[\u200b\u2060\ufeff]")
JOINERS = re.compile("[\u200c\u200d]")
JOINERS_IN_LATIN = re.compile("(?<=[A-Za-z\u00c0-\u024f])[\u200c\u200d]+(?=[A-Za-z\u00c0-\u024f])")


def visible(s, joiners=False):
    """`s` without the characters that print as nothing; `None` stays `None`."""
    if s is None:
        return None
    s = ALWAYS.sub("", s)
    return JOINERS.sub("", s) if joiners else JOINERS_IN_LATIN.sub("", s)
