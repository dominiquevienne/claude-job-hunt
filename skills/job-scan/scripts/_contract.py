#!/usr/bin/env python3
"""An adapter's health CONTRACT, and the CLASS of a failure — #1398, first tranche.

**WHY THIS EXISTS.** jobup.ch lost its JSON-LD on 2026-11-26 and `jobup.py search` exited 6
on every term for six daily scans before anyone opened an issue (#1390). The signal was
there; the rule that should have turned it into an issue was prose in `SKILL.md`, and six
runs did not follow it. The owner, 2026-12-02: « le silent failure ne doit jamais faire
partie des options », and « 500 ne produit pas les mêmes actions qu'une structure HTML
modifiée ».

So this module answers two questions, and only these two, with no network:

1. **What must a run of this adapter produce to count as working?** Each adapter declares
   `RUN_CONTRACT = {"fields": (...)}` at module level: the keys every emitted record carries.
   It is read from the SOURCE by `declared()` (an AST literal, never an import), so the
   guard in `tests/` can hold every adapter to it without running one.
   The name is `RUN_CONTRACT` and not `CONTRACT` because `empleate.py` and `gech.py`
   already use `CONTRACT` for the employment-contract types they translate.
2. **When it fails, which CLASS of failure is it?** `classify()` turns what a run observed
   into one of eight classes, and each class has its OWN exit code (`CLASSES`), so a caller
   can tell a server that is down from a page whose structure changed without reading prose.

**A CLASS IS A HYPOTHESIS, NOT A VERDICT** (owner, 2026-12-02: « une classe présumée
passagère peut finir par s'avérer de longue durée »). The class changes the ACTION — fix
code, wait, ask the owner — and NEVER the visibility: every class has a non-zero code, and
none of them reads « say nothing ». `None` from `classify()` means the contract HELD, and
is the only quiet answer.

The codes 10–17 were free in this directory on 2026-12-02 (no `exit`, no `EXIT_*` in
`skills/` or `bin/` used them). The older codes (2 broken, 3 gone, 5 stale, 6 partial,
7 refused, 8 unknown, 9 paced) mean what they meant; mapping each adapter onto these
classes is a later tranche of #1398, adapter by adapter.
"""
import ast

# name -> (exit code, what we do, who decides, issue kind)
CLASSES = {
    "server_down": (10, "no code change; an issue « board unavailable » at the first failure, "
                        "retried at the next run; the return to green, measured, closes it",
                    "automatic", "board-unavailable"),
    "host_gone": (11, "an issue; the card stays as it is; declaring the host closed is the owner's",
                  "owner", "board-unavailable"),
    "access_refused": (12, "the refusal is recorded with its fingerprint; no workaround",
                       "owner", "board-unavailable"),
    "route_closed": (13, "`route: none` dated, an issue, the country page and the Atlas taken up",
                     "owner", "finding"),
    "structure_changed": (14, "the adapter is broken: an issue « Board broken », what vanished and "
                              "what appeared, then a code fix",
                          "automatic", "board-broken"),
    "partial_degradation": (15, "an issue; the reader is fixed — a field empty everywhere is a "
                                "reading fault until shown otherwise",
                            "automatic", "board-broken"),
    "method_stale": (16, "an issue « finding »; the card is re-measured before it is rewritten",
                     "automatic", "finding"),
    "own_defect": (17, "an issue `bug`", "automatic", "bug"),
}

NETWORK_ERRORS = ("dns", "timeout", "tls", "connection")

# **The command whose records the contract describes.** `search` by default — jobup's, where
# #1398 began — but on 2026-12-04 only 46 of the 319 adapters of the backlog had a `search`
# subcommand: 89 sweep with `list`, 61 with `jobs`. A contract held only on `search` would
# never be checked on those, and their runs would never count as verified. So a contract
# may name its own: `RUN_CONTRACT = {"fields": (...), "sweep": ("list",)}`.
DEFAULT_SWEEP = ("search",)


def sweeps(contract):
    """The commands whose runs are held to `contract`: its `sweep`, or `DEFAULT_SWEEP`."""
    s = contract.get("sweep") if isinstance(contract, dict) else None
    return tuple(s) if s else DEFAULT_SWEEP


def code(classe):
    """The exit code of a class; a name this module does not know raises."""
    return CLASSES[classe][0]


def declared(src):
    """The `RUN_CONTRACT` literal assigned at module level in `src`, or `None` when there is none.

    Read by `ast.literal_eval` on the assignment's value: nothing is imported or executed,
    so an adapter that needs the network, a key or a browser is read like any other.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "RUN_CONTRACT" for t in node.targets):
            try:
                return ast.literal_eval(node.value)
            except ValueError:
                return None
    return None


def _without_contract(src):
    """`src` with the lines of its module-level `RUN_CONTRACT` assignment removed."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    lines = src.split("\n")
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "RUN_CONTRACT" for t in node.targets):
            del lines[node.lineno - 1:node.end_lineno]
            break
    return "\n".join(lines)


def subcommands(src):
    """The subcommand names `src` declares: `add_parser("name"…)` literally, AND the names
    a literal loop feeds it — `for name, fn, help_ in (("recent", …), …): sub.add_parser(name…)`.

    #1398 T5 lot 4: jobberman and yemenhr declare their sweeps in such a loop, and a check that
    read the literal form only refused a contract whose command the script plainly has.
    Only a loop over a LITERAL tuple or list counts: a name computed at run time is not read.
    """
    import re
    names = set(re.findall(r"add_parser\(\s*[\"']([\w-]+)[\"']", src))
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return names
    for node in ast.walk(tree):
        if not isinstance(node, ast.For):
            continue
        tgt = node.target
        first = tgt.elts[0] if isinstance(tgt, ast.Tuple) and tgt.elts else tgt
        if not isinstance(first, ast.Name):
            continue
        fed = any(isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                  and c.func.attr == "add_parser" and c.args
                  and isinstance(c.args[0], ast.Name) and c.args[0].id == first.id
                  for stmt in node.body for c in ast.walk(stmt))
        if not fed:
            continue
        if not isinstance(node.iter, (ast.Tuple, ast.List)):
            continue
        for it in node.iter.elts:   # the items may carry functions: only each head is read
            head = it.elts[0] if isinstance(it, (ast.Tuple, ast.List)) and it.elts else it
            if isinstance(head, ast.Constant) and isinstance(head.value, str):
                names.add(head.value)
    return names


def problems(contract, src=None):
    """What is wrong with a declared contract, as sentences; an empty list means none.

    With `src`, each field must also appear as a key literal (`"title"`) in the script —
    a contract naming a key the script never writes would fail on every run, which is
    loud, but it would be loud about the wrong thing.
    """
    if not isinstance(contract, dict):
        return ["RUN_CONTRACT is not a dict literal"]
    out = []
    extra = sorted(set(contract) - {"fields", "sweep"})
    if extra:
        out.append(f"RUN_CONTRACT has keys this module does not read: {extra}")
    fields = contract.get("fields")
    if not isinstance(fields, (tuple, list)) or not fields or not all(isinstance(f, str) and f for f in fields):
        out.append("RUN_CONTRACT['fields'] must be a non-empty tuple of key names")
        return out
    sweep = contract.get("sweep")
    if sweep is not None and (not isinstance(sweep, (tuple, list)) or not sweep
                              or not all(isinstance(c, str) and c for c in sweep)):
        out.append("RUN_CONTRACT['sweep'] must be a non-empty tuple of command names")
        sweep = None
    if src is not None:
        import re
        # a sweep command the script has no subparser for would never be run, so never checked
        # (the default `search` is not required: a contract without `sweep` predates this key)
        missing = [c for c in (sweep or ()) if c not in subcommands(src)]
        if missing:
            out.append(f"RUN_CONTRACT sweeps {missing}, which the script has no subcommand for")
        # the contract's OWN text names every field, so it is cut out before the search:
        # otherwise this check would hold by construction and measure nothing
        rest = _without_contract(src)
        absent = [f for f in fields if f'"{f}"' not in rest and f"'{f}'" not in rest]
        if absent:
            out.append(f"RUN_CONTRACT names {absent}, which the script never writes as a key")
    return out


def check(contract, records):
    """`(count, empty_everywhere)` for the records a run emitted.

    `empty_everywhere` lists the contract fields that NO record filled — the partial
    degradation of #1398's table. A field empty on some records is the board's own data.
    """
    recs = [r for r in (records or []) if isinstance(r, dict)]
    fields = tuple(contract.get("fields") or ()) if isinstance(contract, dict) else ()
    empty = [f for f in fields if recs and not any(r.get(f) not in (None, "", [], {}) for r in recs)]
    return len(recs), empty


def classify(status=None, error=None, root=False, disallowed=False, antibot=False,
             records=None, witness=None, empty_fields=(), method_mismatch=False):
    """The class of what a run observed, or `None` when the contract held.

    - `status`: the HTTP status of the request that should have carried the data;
    - `error`: `dns`, `timeout`, `tls`, `connection` (the transport) or `exception` (ours);
    - `root`: the failing request was the host's root (a 404 there is a host, not a page);
    - `disallowed`: `robots.txt` now refuses our path or names `Claude-User`;
    - `antibot`: the body is a challenge page, whatever its status;
    - `records`: how many records the run emitted; `witness`: the count the SITE stated;
    - `empty_fields`: contract fields no record filled (`check()`);
    - `method_mismatch`: a browser route did not behave as its card says.

    The ORDER is the reading: a written refusal is read before a 403, a transport error
    before a body, and a zero is a structure change unless the site itself says zero.
    """
    if error == "exception":
        return "own_defect"
    if disallowed:
        return "route_closed"
    if error == "dns":
        return "host_gone"
    if error in NETWORK_ERRORS:
        return "server_down"
    if antibot or status in (401, 403, 429):
        return "access_refused"
    if status is not None and status >= 500:
        return "server_down"            # 522 included: Cloudflare could not reach the origin
    if status in (404, 410) and root:
        return "host_gone"
    if status is not None and status != 200:
        return "structure_changed"      # an address the adapter builds no longer answers
    if method_mismatch:
        return "method_stale"
    if records == 0:
        return None if witness == 0 else "structure_changed"
    if empty_fields:
        return "partial_degradation"
    return None
