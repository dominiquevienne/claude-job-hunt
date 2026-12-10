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
`"boards": {"<host>": "<card>"}` and passes the host it asks. `"held": "<why>"` keeps a board off
whatever the user writes, while a question about its terms is open with the owner. `override_robots` is not this key: it is
for a `Disallow` that a machine reads (§5h).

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

from _override import board_value

CROSSED = "WRITTEN REFUSAL ACKNOWLEDGED"
STOPPED = "WRITTEN REFUSAL, BOARD NOT READ"
EXIT_REFUSED = 7
WHERE = {"terms": "its terms of use", "robots-comment": "a comment of its robots.txt"}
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
    return dict(r, host=host, board=r["boards"][host]) if host in r.get("boards", {}) else r


def stop(r, host=None):
    """Returns only when the user has written the line of this board; otherwise exits before any request."""
    r = of(r, host)
    board = r["board"]
    on, where = acknowledged(board)
    if r.get("held"):
        print(f"[{board}] {STOPPED} — {quoted(r)} No request was made. This is not a zero: the board was not read. It stays off "
              f"whatever config.yml says: {r['held']}. See shared/setup.md 5j", file=sys.stderr)
        sys.exit(EXIT_REFUSED)
    if on:
        if board not in _said:
            print(f"[{board}] {CROSSED} — {quoted(r)} You wrote {where}, so this run reads the board in your name. {STANDS}. "
                  f"To stop: remove that line. See shared/setup.md 5j", file=sys.stderr)
            _said.add(board)
        return
    print(f"[{board}] {STOPPED} — {quoted(r)} No request was made. This is not a zero: the board was not read. It runs once you "
          f"write `boards.{board}.terms_acknowledged: true` in config.yml (consulted: {where}). {STANDS}. See shared/setup.md 5j",
          file=sys.stderr)
    sys.exit(EXIT_REFUSED)


def declared(folder=None):
    """`{card: its refusal}` over every adapter of the directory, read from the source, nothing imported."""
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


def warning(rows):
    """ONE message for all of them, nothing ticked."""
    held, rows = [r for r in rows if r.get("held")], [r for r in rows if not r.get("held")]
    kept = [f"- `{r['board']}` stays off whatever the answer: {r['held']}. {quoted(r)}" for r in held]
    if not rows:
        return "\n".join(["**Off, and nothing to choose yet: the publisher refuses automated access in writing.**", ""] + kept)
    return "\n".join(
        [f"**{len(rows)} board(s) are off, because their publisher refuses automated access in writing. Nothing was requested from them.**", ""]
        + [f"- `{r['board']}`: {quoted(r)}" for r in rows]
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
