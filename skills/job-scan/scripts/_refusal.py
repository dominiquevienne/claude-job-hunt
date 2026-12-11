#!/usr/bin/env python3
"""A publisher that refuses automated access in WORDS: in its terms of use, or in a comment of its
`robots.txt`. `_robots.allowed()` reads directives only, so it answers «allowed» on such a host.

The owner's rule of 2026-12-10 (`shared/setup.md` §5j): such a board is OFF by default. It runs only
when the user has written `boards.<board>.terms_acknowledged: true` in their own `config.yml`, and then
it reads as it always did. A script that serves such a board declares the clause and asks first:

    REFUSED = {"board": "trademe-jobs", "host": "www.trademe.co.nz", "by": "terms", "clause": "§ 3.3",
               "says": "<the sentence, word for word>", "means": "<in English, when it is not>",
               "note": "<what the user must know of its scope, when it is not plain>",
               "at": "https://…", "read": "2026-12-10"}
    ...
    def gate(url):
        _refusal.stop(REFUSED)     # the FIRST line: before the rules file is asked for

- without the line: one sentence on stderr with the clause, its address, its date and the line to
  write; no request, not even for `robots.txt`; exit 7;
- with it: the same clause, said once, and `stop()` returns.

`checked_run.py` keeps both sentences and its `disclaimers` command gives them to the scan report.
`<board>` is the card's name, the one `boards:` uses. An adapter that serves several cards adds
`"boards": {"<host>": "<card>"}` and passes the host it asks; `"words": {"<host>": {"says": …, "at": …}}` when
a host writes its own sentence, so that the stop and the warning both quote that one. `"held": "<why>"` keeps a board off
whatever the user writes, while a question about its terms is open with the owner. `override_robots` is not this key: it is
for a `Disallow` that a machine reads (§5h).

A BOARD READ IN A BROWSER TAB HAS NO SCRIPT to declare anything: its card does (#2315), by its header line
`<!-- terms: forbids-automation · <clause> · <date> -->` and its section «Refused in writing by the publisher».
`declared()` reads both. `checked_run.py tab <card>` asks before the first tab is opened.

THE GROUPED WARNING, said once before a scan and when a board is enabled:

    python3 _refusal.py                 the boards the user enabled, refused in words, not answered yet
    python3 _refusal.py <board> …       the same for boards about to be enabled

It makes no request. A board answered `true` or `false` is not asked about again.
"""

import ast
import glob
import os
import re
import sys

from _cards import declarations
from _override import board_value

CROSSED = "WRITTEN REFUSAL ACKNOWLEDGED"
STOPPED = "WRITTEN REFUSAL, BOARD NOT READ"
EXIT_REFUSED = 7
WHERE = {"terms": "its terms of use", "robots-comment": "a comment of its robots.txt"}
BOARDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "boards")
FIELDS = ("board", "host", "by", "clause", "says", "at", "read")
STANDS = ("The refusal stands whatever the user answers: they go past it in their own name and under their own responsibility. "
          "A browser tab that Claude drives is automation too")

_said = set()


def acknowledged(board):
    """`(True or False, what was consulted)` for `boards.<board>.terms_acknowledged: true`."""
    v, where = board_value(board, "terms_acknowledged")
    return (v or "").strip().lower() == "true", where


def quoted(r):
    """The refusal in one line: who, where it is written, the sentence, its address and its date."""
    place = WHERE[r["by"]] + (f", {r['clause']}" if r["by"] == "terms" else "")
    means = f" (in English: {r['means']})" if r.get("means") else ""
    note = f" Scope: {r['note']}." if r.get("note") else ""
    return f"{r['host']} refuses automated access in {place}: «{r['says']}»{means} — {r['at']}, read {r['read']}.{note}"


def of(r, host):
    """`r` as it reads for the card of `host`, when one adapter serves several."""
    return {**r, **r.get("words", {}).get(host, {}), "host": host, "board": r["boards"][host]} if host in r.get("boards", {}) else r


def answer(r):
    """`(True when the board may be read, the one line to say)`; nothing is printed, nothing is sent."""
    board = r["board"]
    on, where = acknowledged(board)
    if r.get("held"):
        return False, (f"[{board}] {STOPPED} — {quoted(r)} No request was made. This is not a zero: the board was not read. It stays off "
                       f"whatever config.yml says: {r['held']}. See shared/setup.md 5j")
    if on:
        return True, (f"[{board}] {CROSSED} — {quoted(r)} You wrote {where}, so this run reads the board in your name. {STANDS}. "
                      f"To stop: remove that line. See shared/setup.md 5j")
    return False, (f"[{board}] {STOPPED} — {quoted(r)} No request was made. This is not a zero: the board was not read. It runs once you "
                   f"write `boards.{board}.terms_acknowledged: true` in config.yml (consulted: {where}). {STANDS}. See shared/setup.md 5j")


def stop(r, host=None):
    """Returns only when the user has written the line of this board; otherwise exits before any request."""
    r = of(r, host)
    may, line = answer(r)
    if not may:
        print(line, file=sys.stderr)
        sys.exit(EXIT_REFUSED)
    if r["board"] not in _said:
        print(line, file=sys.stderr)
        _said.add(r["board"])


def on_card(board, src):
    """The refusal a card states, or None. One whose section cannot be read is still a refusal: it keeps the board off and
    sends the reader to the card."""
    d = declarations(src)
    m = re.fullmatch(r"forbids-automation\s*·\s*(.+?)\s*·\s*(20\d\d-\d\d-\d\d)", d.get("terms", ""))
    if not m:
        return None
    sec = re.search(r"(?ms)^## Refused in writing by the publisher$(.*?)(?=^## |\Z)", src)
    sec = sec.group(1) if sec else ""

    def part(motif):
        got = re.search(motif, sec, re.M | re.S)
        return " ".join(got.group(1).split()) if got else None
    r = {"board": board, "host": (d.get("hosts") or board).split(",")[0].strip(),
         "by": "robots-comment" if "robots.txt" in m.group(1) else "terms", "clause": m.group(1), "read": m.group(2),
         "says": part(r"^> «(.*?)»$") or f"(the sentence is on the card, shared/boards/{board}.md)",
         "at": part(r"^<(https?://[^>\s]+)>, read ") or f"shared/boards/{board}.md"}
    for key, motif in (("means", r"^In English: (.*?)\.$"), ("note", r"^Scope: (.*?)\.$"), ("held", r"^Held: (.*?)\.$")):
        if part(motif):
            r[key] = part(motif)
    return r


def read_as_forbidden(board, boards=None):
    """The refusal of a card that only records it as `terms-read: forbids-automation · <address> · <date>`, or None (#2273).
    It carries no section to quote, so it sends the reader to the card; it closes the tab all the same."""
    with open(os.path.join(boards or BOARDS, board + ".md"), encoding="utf-8") as fh:
        d = declarations(fh.read())
    m = re.match(r"forbids-automation\b(?:\s*·\s*(\S+))?(?:\s*·\s*(20\d\d-\d\d-\d\d))?", d.get("terms-read", ""))
    if not m:
        return None
    return {"board": board, "host": (d.get("hosts") or board).split(",")[0].strip(), "by": "terms", "clause": "quoted on its card",
            "read": m.group(2) or "on a date the card does not give", "says": f"(the sentence is on the card, shared/boards/{board}.md)",
            "at": m.group(1) or f"shared/boards/{board}.md"}


def declared(folder=None, boards=None):
    """`{card: its refusal}` over every adapter of the directory, read from the source, nothing imported, then over the cards
    that state one no adapter declares: the boards read in a tab."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder or os.path.dirname(os.path.abspath(__file__)), "*.py"))):
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        if not re.search(r"(?m)^REFUSED = \{", src):
            continue
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "REFUSED" for t in node.targets):
                r = ast.literal_eval(node.value)
                for host in r.get("boards", {r["host"]: r["board"]}):
                    out[of(r, host)["board"]] = of(r, host)
    for path in sorted(glob.glob(os.path.join(boards or BOARDS, "*.md"))):
        board = os.path.basename(path)[:-3]
        if board not in out and board != "README":
            with open(path, encoding="utf-8") as fh:
                r = on_card(board, fh.read())
            if r:
                out[board] = r
    return out


def unanswered(boards, refusals):
    """The named boards, or the enabled ones, whose refusal the user has not answered with `true` or `false`."""
    for board, r in sorted(refusals.items()):
        if boards and board not in boards:
            continue
        if not boards and (board_value(board, "enabled")[0] or "").strip().lower() != "true":
            continue
        if (board_value(board, "terms_acknowledged")[0] or "").strip().lower() not in ("true", "false"):
            yield r


def by_publisher(rows):
    """`[("`a`, `b`", the refusal)]`: one sentence said once, with every board it covers."""
    same = {}
    for r in rows:
        same.setdefault((r["says"], r["at"]), []).append(r)
    return [(", ".join(f"`{r['board']}`" for r in g), dict(g[0], host=", ".join(dict.fromkeys(r["host"] for r in g)))) for g in same.values()]


def warning(rows):
    """ONE message for all of them, nothing ticked."""
    held, rows = [r for r in rows if r.get("held")], [r for r in rows if not r.get("held")]
    kept = [f"- `{r['board']}` stays off whatever the answer: {r['held']}. {quoted(r)}" for r in held]
    if not rows:
        return "\n".join(["**Off, and nothing to choose yet: the publisher refuses automated access in writing.**", ""] + kept)
    return "\n".join(
        [f"**{len(rows)} board(s) are off, because their publisher refuses automated access in writing. Nothing was requested from them.**", ""]
        + [f"- {names}: {quoted(r)}" for names, r in by_publisher(rows)]
        + ["", f"{STANDS}.", "",
           "Which of these does the user keep? None is chosen in advance, and no answer means off. For each one they name, "
           "`terms_acknowledged: true` under that board in config.yml: it is then read as before. For each one they refuse, "
           "`terms_acknowledged: false`: it stays off and is not asked about again. Either way the scan report says which boards were not read."]
        + ([""] + kept if kept else []))


def main(argv):
    where = board_value("", "enabled")[1]
    if not argv and " in " not in where:
        print(f"ERROR: which boards are enabled is unknown: {where}", file=sys.stderr)
        return 1
    rows = list(unanswered(argv, declared()))
    print(warning(rows) if rows else "No board to ask about: none of these is refused in writing without the user's answer.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
