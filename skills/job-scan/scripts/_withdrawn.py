"""A board WITHDRAWN by the owner: its script stays in the repository and refuses to run (#2273, Q96).

The owner, 2026-12-24 (Q96, «ii»): «il nous faut d'abord lire les terms of use d'un site avant de le
fournir à l'utilisateur. En l'absence de terms of use après recherche, l'adaptateur est mergé». Terms
searched for and not found (`none-found`) may ship; terms that exist and could not be read
(`unreadable`) are withdrawn until they are read. A board closed by the owner is withdrawn the same way.

This is NOT `_refusal.py`. A written refusal is the user's to cross (`terms_acknowledged: true`); a
withdrawal is the owner's, and NO key in config.yml reopens it. A script declares it as a pure literal,
read by `ast.literal_eval` in the tests:

    WITHDRAWN = {"board": "mabumbe", "why": "its terms exist and could not be read",
                 "decided": "Q96", "since": "2026-12-24", "card": "shared/boards/mabumbe.md"}
    ...
    def main():
        _withdrawn.stop(WITHDRAWN)     # the FIRST line: before arguments, before any request

It prints one line and exits 9 (the run did not happen here): `checked_run.py` records it as
`withdrawn`, never as a failure, and `board_health.py report` lists it apart.
"""

import ast
import os
import sys

LINE = "WITHDRAWN, BOARD NOT OFFERED"
EXIT_WITHDRAWN = 9
FIELDS = ("board", "why", "decided", "since", "card")


def sentence(w):
    return (f"{LINE} — {w['board']}: {w['why']} (owner, {w['decided']}, {w['since']}). "
            f"No key in config.yml reopens it; {w['card']} says what would.")


def stop(w):
    """Never returns: one line on stderr, exit 9, no request."""
    missing = [f for f in FIELDS if not w.get(f)]
    if missing:
        raise ValueError(f"WITHDRAWN lacks {', '.join(missing)}")
    print(sentence(w), file=sys.stderr)
    sys.exit(EXIT_WITHDRAWN)


def declared_in(path):
    """The `WITHDRAWN` literal of the script at `path`, or None — read by `ast`, never run."""
    try:
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
    except (OSError, SyntaxError):
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "WITHDRAWN" for t in node.targets):
            return ast.literal_eval(node.value)
    return None


def scripts(folder=None):
    """`{script name: WITHDRAWN}` for every script of `folder` (this one by default) that declares it."""
    folder = folder or os.path.dirname(os.path.abspath(__file__))
    out = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(".py"):
            w = declared_in(os.path.join(folder, name))
            if w:
                out[name] = w
    return out
