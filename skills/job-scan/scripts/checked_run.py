#!/usr/bin/env python3
"""Run an adapter, and **check its contract on its own output** — #1398, second tranche.

    python3 "$S/checked_run.py" run "$S/jobup.py" search --site jobup --term developpeur
    python3 "$S/checked_run.py" last-verified          # {adapter: last run that HELD}
    python3 "$S/checked_run.py" disclaimers --since 2026-12-10T06:00:00Z   # for the scan report

**WHY THIS EXISTS.** jobup.ch lost its JSON-LD on 2026-11-26 and `jobup.py search` exited 6
on every term for six daily scans before anyone opened an issue (#1390). The owner,
2026-12-02: the check runs « à chaque lancement d'adaptateur, sur la machine de
l'utilisateur », and « le silent failure ne doit jamais faire partie des options ».

**WHAT IT DOES, AND WHAT IT DOES NOT.**

- It runs the adapter as a child and passes the child's stdout through **byte for byte**,
  then its stderr. A caller that read the adapter directly reads the same lines here.
- It makes **no request of its own**: the contract is checked on what the run emitted
  (`_contract.check`) and the failure is classed on what the run said (`_contract.classify`)
  — its exit code, its records, and the words of its own stderr.
- It prints ONE line, `CONTRACT <adapter>: …`, last on stderr, and exits with the CLASS's
  code (10–17, `_contract.CLASSES`), or 0 when the contract held.
- On every run that ends in a class it writes the `board-request` report of that failure,
  in the same run (`_failure_report.py`, #1398 T3), and names the file on stderr.
- It appends one JSON line per run to `<workspace>/board-health/runs.jsonl`: when, which
  adapter and site, the child's exit, the class, the record count, the empty fields.
  **An append log and not a table of last states**, because #1398 asks for the date of the
  first failure, the number of failing runs and the date of the last success, and an
  alternation between failure and green « est un signal en soi » — all of which a
  last-state table would erase. `last_verified()` reads it.

**A WRITTEN REFUSAL CROSSED IS SAID IN THE REPORT** (owner, 2026-12-10, Q39: «le plugin doit
offrir à l'utilisateur la possibilité de passer outre mais doit lui afficher un disclaimer»).
Under the user's own `boards.<board>.override_robots: true`, the child prints the refusal it
crosses on stderr, where a user never looks. This launcher keeps that line in the run's log
entry (`crossed`), whatever the run's outcome, and `disclaimers --since <start of the scan>`
prints them all, ready to paste. It exits 1 when the log cannot be read: a scan whose
crossings are unknown must not report that there were none.

**AND SO IS A BOARD THAT A WRITTEN REFUSAL KEPT FROM RUNNING** (#2273). An adapter whose publisher
refuses in words (`_refusal.py`, `shared/setup.md` §5j) sends nothing and exits 7 until the user has
written `terms_acknowledged`. That is a known state, not a failure: no class, no `board-request` report, exit 9, never a verified run. The sentence
goes to the log entry (`stopped`), and `disclaimers` prints it in a block of its own.

**THE INVARIANT, tested:** this launcher exits 0 **only** when the child exited 0 and the
contract held. A child's non-zero exit is never turned into a zero — the one exception is 9
(`EXIT_PACED`, `EXIT_NEEDS_BROWSER`), which says the run did NOT happen here (a crawl delay,
or a route that is the browser's), and which is passed through as 9, logged `unverified`,
and never counted as a verified run.

**A CLASS IS A HYPOTHESIS** (owner, 2026-12-02). The adapters' own codes predate #1398 and
mean what they meant (2 broken, 3 gone, 5 stale, 6 partial, 7 refused, 8 rules unreadable);
the words of the child's stderr come first (a transport error, an HTTP status, a challenge
page), and the code table only decides what those words leave open. Teaching each adapter
to state its observation in the classes' own terms is a later tranche, adapter by adapter.

**WHAT A SWEEP IS HELD TO.** The contract's fields describe the records of a sweep, so
they are checked on the contract's `sweep` commands — `search` when it names none, `list` or
`jobs` for the adapters that sweep under those names (#1398 T5). Any other command (`ad`,
`count`…) is still classed on failure, but a success there is not a verified run. An adapter still in
`tests/contract-backlog.txt` (no `RUN_CONTRACT` yet) is held to the count alone, and its log
line says `contract: undeclared` — a count-only check is not dressed as a full one.
"""
import argparse
import datetime as _dt
import json
import os
import re
import subprocess
import urllib.parse
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import _console  # noqa: F401,E402  (patches argparse's writer -- see #1166)
from _contract import CLASSES, DEFAULT_SWEEP, check, classify, code, declared, sweeps  # noqa: E402
from _decode import decode_body  # noqa: E402
from _failure_report import write as write_report  # noqa: E402
import _refusal  # noqa: E402
from _refusal import CROSSED, EXIT_REFUSED, STOPPED  # noqa: E402
from _withdrawn import LINE as WITHDRAWN  # noqa: E402
from _gated import PARTIAL  # noqa: E402
from _robots import CROSSED_MARK  # noqa: E402
from _cache_age import read_fresh_route, read_page_ages  # noqa: E402

EXIT_UNVERIFIED = 9          # the child's 9 passes through: the run did not happen here
SWEEP_COMMANDS = DEFAULT_SWEEP   # when the adapter declares no `sweep` of its own

# The adapters' own codes, read ONLY when the child's words leave the class open.
_BY_CODE = {
    2: "structure_changed",     # EXIT_BROKEN, unless its words say transport or refusal
    3: "host_gone",
    5: "partial_degradation",   # EXIT_STALE: the rows are good, the list is not today's
    7: "route_closed",          # the rules refuse this path (`_robots.allowed` False)
    8: "server_down",           # the rules could not be read: the host did not answer normally
}

_TRACEBACK = "Traceback (most recent call last)"
_DNS = re.compile(r"Name or service not known|nodename nor servname|getaddrinfo failed|"
                  r"NXDOMAIN|No address associated|Temporary failure in name resolution", re.I)
_TIMEOUT = re.compile(r"timed out|TimeoutError|ReadTimeout", re.I)
_TLS = re.compile(r"SSLError|SSL:|CERTIFICATE_VERIFY|certificate verify failed", re.I)
_CONNECTION = re.compile(r"Connection refused|Connection reset|RemoteDisconnected|"
                         r"Network is unreachable|URLError", re.I)
_ANTIBOT = re.compile(r"challenge page|captcha|cf-chl|anti-?bot", re.I)
_STATUS = re.compile(r"\bHTTP(?:\s+status)?[\s:/]+([1-5]\d\d)\b|\bstatus[\s=:]+([1-5]\d\d)\b", re.I)


def observed(returncode, stderr):
    """The `classify()` arguments that the child's exit code and stderr support."""
    err = stderr or ""
    kw = {}
    if _TRACEBACK in err:
        kw["error"] = "exception"
    elif _DNS.search(err):
        kw["error"] = "dns"
    elif _TIMEOUT.search(err):
        kw["error"] = "timeout"
    elif _TLS.search(err):
        kw["error"] = "tls"
    elif _CONNECTION.search(err) and returncode != 0:
        kw["error"] = "connection"
    if _ANTIBOT.search(err) and returncode != 0:
        kw["antibot"] = True
    statuses = [int(a or b) for a, b in _STATUS.findall(err)]
    bad = [s for s in statuses if s != 200]
    if bad and returncode != 0:
        kw["status"] = bad[0]
    if returncode == 7:
        kw["disallowed"] = True
    return kw


_NO_SUCH_COMMAND = re.compile(r"invalid choice: '([^']+)'")


def wrong_command(args, stderr, contract):
    """The line that names a sub-command the adapter does not have (#2872), or None.

    `SKILL.md` once wrote every sweep as `<script>.py search …`; `ats.py` has no `search`, and
    argparse's exit 2 was filed as our own defect with no word on why."""
    m = _NO_SUCH_COMMAND.search(stderr or "")
    if not (args and m and m.group(1) == args[0]):
        return None
    sweep = "`, `".join(sweeps(contract)) if contract else None
    return (f"`{args[0]}` is not a command of this adapter"
            + (f"; its sweep is `{sweep}` (its RUN_CONTRACT)" if sweep else "")
            + ". The call was wrong, not the board: take the command from the card (#2872).")


def last_words(stderr, limit=240):
    """The child's last non-empty stderr line, cut to `limit` characters, or None."""
    lines = [ln.strip() for ln in (stderr or "").splitlines() if ln.strip()]
    if not lines:
        return None
    s = lines[-1]
    return s if len(s) <= limit else s[:limit - 1] + "…"


_DECODER = json.JSONDecoder()


def records_of(stdout):
    """The records a run printed: every JSON object on stdout, whatever its layout.

    **#1398 T5, measured 2026-12-07 on live runs: 27 adapters print ONE indented object**
    — `{"source": …, "ads": [ … ]}` — rather than one record per line. Read line by line,
    such a run counted ZERO records, so a healthy sweep was classed `structure_changed` on
    every run and no contract could ever hold for it. The stream is now read value by
    value (`raw_decode`, indented or not), and an envelope whose `ads` is a list of objects
    stands for those objects. Anything that does not parse is skipped, as before.
    """
    s, i, out = stdout or "", 0, []
    while True:
        j = s.find("{", i)
        if j < 0:
            return out
        try:
            obj, end = _DECODER.raw_decode(s, j)
        except ValueError:
            i = j + 1
            continue
        i = end
        if isinstance(obj, dict):
            ads = obj.get("ads")
            # An empty `ads` is an envelope too: it counts zero, never the envelope itself.
            if isinstance(ads, list) and all(isinstance(x, dict) for x in ads):
                out.extend(ads)
            else:
                out.append(obj)


# What an adapter writes when it READ adverts and none of them is open (`_open.Open.said()`). The number
# read is in the sentence and is never 0: a broken adapter that only says «0 open today» stays a failure.
ZERO_READ = re.compile(r"(?<!\d)0 open today among the [1-9]\d* read\b")
# #2346: the sentences of `_open.kept_zero()` and `_open.stated_zero()`. Each carries its witness: adverts read
# and filtered out, or the board's own statement that the search has no result. Any other «0» stays a failure.
ZERO_KEPT = re.compile(r"(?<!\d)0 kept among the [1-9]\d* read\b")
ZERO_STATED = re.compile(r"\bthe board itself states 0 for this search \([^)]+\)")
ZEROS = (ZERO_READ, ZERO_KEPT, ZERO_STATED)


def zero_witness(stderr):
    """The words in which a run said its zero with a witness, or None."""
    for pattern in ZEROS:
        m = pattern.search(stderr or "")
        if m:
            return m.group(0)
    return None


def zero_said(count, stderr):
    """A run that emitted nothing and says why: the board's state, not a broken adapter (#2166, #2346)."""
    return count == 0 and zero_witness(stderr) is not None


def verdict(returncode, stdout, stderr, contract, sweep):
    """`(class or None, records, empty_fields, verified)` for one finished run.

    `verified` is True only for a sweep whose contract HELD: the one outcome that moves the
    adapter's last verified date.
    """
    records = records_of(stdout)
    count, empty = check(contract or {}, records)
    if returncode == EXIT_UNVERIFIED:
        return None, count, empty, False
    kw = observed(returncode, stderr)
    cut = partial(stderr)
    if returncode == 0 and cut:     # the adapter went to its end over pages that were never sent (#2327)
        codes = [int(a or b) for line in cut for a, b in _STATUS.findall(line)]
        return classify(**({"status": codes[0]} if codes else {"error": kw.get("error", "connection")})), count, empty, False
    if returncode == 0:
        if not sweep or zero_said(count, stderr):
            return None, count, empty, False
        classe = classify(records=count, empty_fields=empty, **kw)
        return classe, count, empty, classe is None
    if (stderr or "").lstrip().lower().startswith("usage:") and "error" not in kw:
        kw["error"] = "exception"   # argparse refused OUR call: the caller's defect, not the board's
    classe = classify(records=count, empty_fields=empty, **kw) if kw else None
    if classe is None:
        classe = _BY_CODE.get(returncode)
    if classe is None and returncode == 6:
        classe = "structure_changed" if count == 0 else "partial_degradation"
    if classe is None:
        classe = "own_defect"       # a code outside the adapters' convention, or 1 with no words
    return classe, count, empty, False


EXIT_STALE = 5                  # the adapters' own: the rows are good, the list is not today's


def fresh_route_order(adapter, site, where):
    """What the session does next with a stale list (#2686): TAKE the measured route, not offer it."""
    if where:
        return (f"FRESH ROUTE {adapter} ({site}): **take it now, in this run, without asking** when the Chrome "
                f"tools are connected — the same searches in one tab, as {where} says, then "
                f"`checked_run.py browser {site} …`. The user enabled this board and its card gives the "
                f"route. Stop at a challenge that stays on screen; click nothing. Without Chrome, the report "
                f"says how old this list is and that its latest advertisements are missing.")
    return (f"FRESH ROUTE {adapter} ({site}): **none established** — the report must say how old this "
            f"list is and that its latest advertisements are missing; no other route gives them today.")


def partial(stderr):
    """The sentences of a run that a refusal or a silence cut short (`_gated.py`), in order."""
    return [x.strip() for x in (stderr or "").splitlines() if x.strip().startswith(PARTIAL)]


# «120 of the 1 336», «3 of 27 page(s)»: the adapter's own count against the number the site states.
_OF = re.compile(r"\d[\d\s.,']* (?:\S+ ){0,3}?of (?:the |about )?\d")


def said_of(stderr):
    """The adapter's own last sentence that sets what it read against a stated number, or None."""
    return next((x.strip() for x in reversed((stderr or "").splitlines()) if _OF.search(x) and PARTIAL not in x), None)


def crossed(stderr):
    """The announcements of a crossed refusal in a child's stderr, in order, each once."""
    out = []
    for line in (stderr or "").splitlines():
        line = line.strip()
        if (CROSSED_MARK in line or CROSSED in line) and line not in out:
            out.append(line)
    return out


def withdrawn_line(returncode, stderr):
    """The sentence of an owner's withdrawal that kept the adapter from running, or None (`_withdrawn.py`, Q96)."""
    if returncode != EXIT_UNVERIFIED:
        return None
    return next((x.strip() for x in (stderr or "").splitlines() if WITHDRAWN in x), None)


def stopped(returncode, stderr):
    """The sentence of a written refusal that kept the adapter from running, or None (`_refusal.py`)."""
    if returncode != EXIT_REFUSED:
        return None
    return next((x.strip() for x in (stderr or "").splitlines() if STOPPED in x), None)


def disclaimers(log, since, field="crossed"):
    """`[(adapter, line, first run's date)]`: every refusal crossed by a run dated `since` or later;
    with `field="stopped"`, every one that kept its board from being read; with `field="partial"`, every run cut short."""
    seen, out = set(), []
    for e in entries(log):
        if (e.get("at") or "") < since:
            continue
        for line in e.get(field) or []:
            if (e.get("adapter"), line) not in seen:
                seen.add((e.get("adapter"), line))
                out.append((e.get("adapter"), line, e["at"]))
    return out


def stopped_block(rows):
    """The boards the user enabled that a written refusal kept from being read, or nothing."""
    if not rows:
        return ""
    return "\n".join(["**Boards you enabled that were NOT read: their publisher refuses automated access in writing.** "
                      "They found nothing because nothing was asked. Whether they are read is your decision; "
                      "each line gives what to write."]
                     + [f"- **{adapter}**, run of {at}: {line}" for adapter, line, at in rows])


def withdrawn_block(rows):
    """The boards the user enabled that the owner has withdrawn (Q96), or nothing."""
    if not rows:
        return ""
    return "\n".join(["**Boards you enabled that the owner has WITHDRAWN: they are no longer offered, and no "
                      "setting reopens them.** They found nothing because nothing was asked."]
                     + [f"- **{adapter}**, run of {at}: {line}" for adapter, line, at in rows])


def partial_block(rows):
    """The boards read in part only, or nothing: neither complete nor empty."""
    if not rows:
        return ""
    return "\n".join(["**Boards read IN PART only: the site refused or stopped answering, and the run stopped there.** "
                      "Their adverts are missing from this report beyond what is counted below."]
                     + [f"- **{adapter}**, run of {at}: {line}" for adapter, line, at in rows])


def disclaimer_block(rows, since):
    """What the scan report carries, as it stands: the act first, then each refusal in its own words."""
    if not rows:
        return f"No written refusal was crossed by a run since {since}."
    lines = ["**Written refusals crossed or acknowledged in this scan, because you enabled them.** The sites below "
             "refuse this route in writing. The requests left from your address: if a site blocks "
             "someone, it blocks you."]
    for adapter, line, at in rows:
        dated = "" if CROSSED in line or "rules read" in line or "date the rules were read" in line else \
            " (This adapter's own announcement carries no date for the rules: its card has it.)"
        lines.append(f"- **{adapter}**, run of {at}: {line}{dated}")
    return "\n".join(lines)


def _site(argv):
    for flag in ("--site", "--host", "--country"):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 < len(argv):
                return argv[i + 1]
    return None


def default_log():
    try:
        from _secrets import _workspace
        ws = _workspace()
    except Exception:  # noqa: BLE001 - a missing workspace is said, never invented
        ws = os.environ.get("JOB_HUNT_HOME")
    return os.path.join(ws, "board-health", "runs.jsonl") if ws else None


def run(script, args, log=None, now=None, out=None, err=None):
    """Run `script args…`, pass its output through, check, log; return the exit code."""
    out = out or sys.stdout
    err = err or sys.stderr
    adapter = os.path.splitext(os.path.basename(script))[0]
    try:
        with open(script, encoding="utf-8") as fh:
            contract = declared(fh.read())
    except OSError as exc:
        err.write(f"CONTRACT {adapter}: own_defect (exit {code('own_defect')}) — "
                  f"the adapter could not be read: {exc}\n")
        return code("own_defect")
    child = subprocess.run([sys.executable, script, *args], capture_output=True)
    stdout, _enc = decode_body(child.stdout)
    stderr, _enc = decode_body(child.stderr)
    if hasattr(out, "buffer"):
        out.flush()
        out.buffer.write(child.stdout)
        out.buffer.flush()
    else:
        out.write(stdout)
    err.write(stderr)
    sweep = bool(args) and args[0] in (sweeps(contract) if contract else SWEEP_COMMANDS)
    classe, count, empty, verified = verdict(child.returncode, stdout, stderr, contract, sweep)
    when = (now or _dt.datetime.now(_dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = {"at": when, "adapter": adapter, "site": _site(args),
             "command": args[0] if args else None, "child_exit": child.returncode,
             "class": classe, "records": count, "empty_fields": empty,
             "contract": "declared" if contract else "undeclared",
             "verified": verified,
             "unverified": child.returncode == EXIT_UNVERIFIED}
    kept_out = stopped(child.returncode, stderr)
    gone = withdrawn_line(child.returncode, stderr)
    if gone:
        classe, entry["class"], entry["unverified"], entry["withdrawn"] = None, None, True, [gone]
    if kept_out:
        classe, entry["class"], entry["unverified"], entry["stopped"] = None, None, True, [kept_out]
    cut = partial(stderr)
    if cut:
        own = said_of(stderr)
        tail = f" {count} record(s) emitted. " + (f"The adapter's own count: «{own}»" if own else "The adapter states no total.")
        entry["partial"] = [line + tail for line in cut]
        err.write(f"PARTIAL {adapter}: this run was cut short, {count} record(s) emitted. "
                  f"The scan report must say so: `checked_run.py disclaimers`.\n")
    ages = read_page_ages(stderr)
    if ages:
        entry["page_ages"] = ages       # #2686: a day's freshness reads back without a new run
    route = read_fresh_route(stderr) if child.returncode == EXIT_STALE else None
    if route:
        site, where = route
        entry["fresh_route"] = {"site": site, "browser": where}
        err.write(fresh_route_order(adapter, site, where) + "\n")
    over = crossed(stderr)
    if over:
        entry["crossed"] = over
        err.write(f"DISCLAIMER {adapter}: this run crossed {len(over)} written refusal(s) under the "
                  f"user's own key. The scan report must say so: `checked_run.py disclaimers`.\n")
    last = last_words(stderr) if child.returncode else None
    if last:
        entry["stderr_last"] = last     # #2872: ten `own_defect` lines kept no word of why
    wrong = wrong_command(args, stderr, contract) if child.returncode else None
    if wrong:
        entry["usage"] = wrong
        err.write(f"USAGE {adapter}: {wrong}\n")
    if classe:
        exit_code = code(classe)
        _num, action, decider, kind = CLASSES[classe]
        err.write(f"CONTRACT {adapter}: {classe} (exit {exit_code}; the adapter exited "
                  f"{child.returncode}, {count} record(s)) — {action}. Decides: {decider}. "
                  f"Issue: {kind}. A class is a hypothesis, not a verdict.\n")
    elif gone:
        exit_code = EXIT_UNVERIFIED
        err.write(f"CONTRACT {adapter}: withdrawn (exit 9) — the owner withdrew this board: no request, no zero, "
                  f"no defect, and no key reopens it. The scan report must say so: `checked_run.py disclaimers`.\n")
    elif kept_out:
        exit_code = EXIT_UNVERIFIED
        err.write(f"CONTRACT {adapter}: off (exit 9) — the publisher refuses in writing and the user has not acknowledged it: "
                  f"no request, no zero, no defect. The scan report must say so: `checked_run.py disclaimers`.\n")
    elif child.returncode == EXIT_UNVERIFIED:
        exit_code = EXIT_UNVERIFIED
        err.write(f"CONTRACT {adapter}: unverified (exit 9) — the run did not happen here; "
                  f"this is not a verified run.\n")
    elif verified:
        exit_code = 0
        what = ("fields " + ",".join(contract["fields"]) + " filled") if contract \
            else "count only, no RUN_CONTRACT declared yet"
        err.write(f"CONTRACT {adapter}: held — {count} record(s), {what}.\n")
    elif sweep:
        exit_code = 0
        err.write(f"CONTRACT {adapter}: nothing open — the adapter says «{zero_witness(stderr)}». "
                  f"Not a failure, and not counted as a verified run: no field was seen.\n")
    else:
        exit_code = 0
        err.write(f"CONTRACT {adapter}: not a sweep ({entry['command']}) — exit 0, "
                  f"not counted as a verified run.\n")
    entry["exit"] = exit_code
    log = log if log is not None else default_log()
    if log:
        try:
            os.makedirs(os.path.dirname(log), exist_ok=True)
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as exc:
            err.write(f"CONTRACT {adapter}: this run was NOT recorded ({exc}).\n")
    else:
        err.write(f"CONTRACT {adapter}: this run was NOT recorded — no workspace resolved "
                  f"(JOB_HUNT_HOME unset).\n")
    if classe:
        _report(adapter, entry, log, stderr, args, err)
    return exit_code


# #1398 T6 — a BROWSER route has no child process to watch: the session that drives the user's
# browser reads the list and the first advert, and hands what it SAW to `browser()`. The contract
# is the same for every browser card, because what the session reads is the same: an advert has
# a title, an address, and a body. No text of the advert is kept — its length only.
BROWSER_CONTRACT = {"fields": ("title", "url", "text")}
# #2472: a recipe that reads the list and never an advert page (the page counts views: 108.jobs, Bossjob).
# Its contract is the list's own: the first card's title and its address, which carries the key.
LIST_ONLY_CONTRACT = {"fields": ("title", "url")}
BOARDS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shared", "boards"))


def _tab_rules(card, url):
    """(crossed, stopped) lines for one tab address, from the host's `robots.txt` (#2347).

    `_robots.allowed()` with the board's key: under the user's `boards.<card>.override_robots: true`
    a written «no» turns into a crossing, announced with `CROSSED_MARK`; without it, the «no» stands
    and no tab is opened. A rules file that could not be read opens, as everywhere (#283)."""
    import _robots
    u = urllib.parse.urlsplit(url or "")
    if u.scheme not in ("http", "https") or not u.hostname:
        return [], [f"TAB {card}: {url!r} is not an address — open nothing."]
    path = (u.path or "/") + (f"?{u.query}" if u.query else "")
    v = _robots.allowed(u.hostname, path, board=card)
    if v.get("kind") == "override":
        return [v["reason"]], []
    if v.get("allowed") is False:
        return [], [f"ROBOTS REFUSAL — {u.hostname} disallows {v.get('rule')!r} to every agent, a browser included, "
                    f"and boards.{card}.override_robots is not set: open no tab on {path!r}."]
    return [], []


def tab(card, log=None, now=None, err=None, boards=None, url=None):
    """Before the FIRST tab on a board (#2315): 0 when it may be opened, 9 when its publisher refuses automated access in
    writing and the user has not acknowledged it. Either way the refusal is logged, so the scan report says it. No request.

    With `url` (#2347), the address itself is also held against the host's rules: a `Disallow` the user crossed with
    `override_robots` is logged as crossed, so `disclaimers` names it; one the user did not cross keeps the tab shut (9).
    That reading is the one request this makes: `robots.txt`, never the page."""
    err = err or sys.stderr
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", card or "") or not os.path.exists(os.path.join(boards or BOARDS, card + ".md")):
        err.write(f"TAB {card}: own_defect (exit {code('own_defect')}) — no card shared/boards/{card}.md: open nothing.\n")
        return code("own_defect")
    over, shut = [], []
    r = _refusal.declared(boards=boards).get(card) or _refusal.read_as_forbidden(card, boards)
    if r:
        may, line = _refusal.answer(r)
        err.write(line + "\n")
        (over if may else shut).append(line)
    if url and not shut:
        o, s = _tab_rules(card, url)
        over += o
        shut += s
        for line in s:
            err.write(line + "\n")
    out = EXIT_UNVERIFIED if shut else 0
    if not over and not shut:
        err.write(f"TAB {card}: may be opened — its card states no written refusal of automated access"
                  + (" and the rules do not refuse this address." if url else ".") + "\n")
        return 0
    err.write(f"TAB {card}: " + ("OFF (exit 9) — open no tab on this site" if shut else
                                 "may be opened, in the user's name; the refusal it crosses goes to the report") + ".\n")
    entry = {"at": (now or _dt.datetime.now(_dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"), "adapter": card + ".browser",
             "site": None, "route": "browser", "command": "tab", "child_exit": None, "class": None, "records": 0, "empty_fields": [],
             "contract": "declared", "verified": False, "unverified": True, "exit": out}
    if over:
        entry["crossed"] = over
    if shut:
        entry["stopped"] = shut
    log = log if log is not None else default_log()
    try:
        if not log:
            raise OSError("no workspace resolved, JOB_HUNT_HOME unset")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as exc:
        err.write(f"TAB {card}: this was NOT recorded ({exc}): say it in the report yourself.\n")
    return out


def browser(card, listed, title=None, url=None, text_chars=0, witness=None, status=None,
            antibot=False, mismatch=None, log=None, now=None, err=None, boards=None, list_only=False):
    """Check a browser sweep's contract on its FIRST advert; log it, report it; return the code.

    `listed`: the adverts the list page showed; `title`, `url`, `text_chars`: the first advert as
    read; `witness`: the count the site itself states, when it states one; `status`, `antibot`:
    what the browser landed on; `mismatch`: in words, what did not behave as the card says.

    `list_only` (#2472): the card's recipe reads the list and never opens an advert page. The
    contract is then held on the first CARD (title, address), no body is asked for, and the run
    says that no advert page was read. A body passed with it is our defect: nothing was read.
    """
    err = err or sys.stderr
    boards = boards or BOARDS
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", card or "") or not os.path.exists(os.path.join(boards, card + ".md")):
        err.write(f"CONTRACT {card}: own_defect (exit {code('own_defect')}) — no card "
                  f"shared/boards/{card}.md: the caller named a board that does not exist; nothing logged.\n")
        return code("own_defect")
    if list_only and (text_chars or 0) > 0:
        err.write(f"CONTRACT {card}.browser: own_defect (exit {code('own_defect')}) — `--list-only` with a body of "
                  f"{text_chars} characters: a list-only recipe reads no advert page; nothing logged.\n")
        return code("own_defect")
    adapter = card + ".browser"
    records = [] if not listed else [{"title": (title or "").strip(), "url": (url or "").strip(),
                                      "text": "x" if (text_chars or 0) > 0 else ""}]
    count, empty = check(LIST_ONLY_CONTRACT if list_only else BROWSER_CONTRACT, records)
    count = listed or 0
    classe = classify(status=status, antibot=antibot, records=count, witness=witness,
                      empty_fields=empty, method_mismatch=bool(mismatch))
    when = (now or _dt.datetime.now(_dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = {"at": when, "adapter": adapter, "site": None, "route": "browser",
             "command": "first-ad", "child_exit": None, "class": classe, "records": count,
             "empty_fields": empty, "contract": "declared", "verified": classe is None,
             "unverified": False, "exit": code(classe) if classe else 0}
    if list_only:
        entry["list_only"] = True
    words = "; ".join(x for x in (
        f"listed {count}" + (f", the site states {witness}" if witness is not None else ""),
        f"status {status}" if status is not None else "",
        "a challenge page" if antibot else "",
        (f"first card: title {'read' if (title or '').strip() else 'EMPTY'}, url {'read' if (url or '').strip() else 'EMPTY'}; "
         "list only, no advert page read" if list_only else
         f"title {'read' if (title or '').strip() else 'EMPTY'}, url {'read' if (url or '').strip() else 'EMPTY'}, "
         f"body {text_chars or 0} characters") if listed else ("list only, no advert page read" if list_only else ""),
        f"not as the card says: {mismatch}" if mismatch else "") if x)
    if classe:
        _num, action, decider, kind = CLASSES[classe]
        err.write(f"CONTRACT {adapter}: {classe} (exit {entry['exit']}; {words}) — {action}. "
                  f"Decides: {decider}. Issue: {kind}. A class is a hypothesis, not a verdict.\n")
    else:
        err.write(f"CONTRACT {adapter}: held — {words}.\n")
    log = log if log is not None else default_log()
    if log:
        try:
            os.makedirs(os.path.dirname(log), exist_ok=True)
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError as exc:
            err.write(f"CONTRACT {adapter}: this run was NOT recorded ({exc}).\n")
    else:
        err.write(f"CONTRACT {adapter}: this run was NOT recorded — no workspace resolved "
                  f"(JOB_HUNT_HOME unset).\n")
    if classe:
        _report(adapter, entry, log, words, [], err)
    return entry["exit"]


def _report(adapter, entry, log, stderr, args, err):
    """#1398 T3: the `board-request` report of this failure, written in this run."""
    if not log:
        err.write(f"REPORT {adapter}: NOT written — no workspace resolved; the failure above is "
                  f"the only trace of this run. Invoke `board-request` (§2b) now.\n")
        return
    workspace = os.path.dirname(os.path.dirname(os.path.abspath(log)))
    try:
        path = write_report(workspace, entry, entries(log) or [entry], stderr, args)
    except OSError as exc:
        err.write(f"REPORT {adapter}: NOT written ({exc}). Invoke `board-request` (§2b) now.\n")
        return
    err.write(f"REPORT {adapter}: {path} — the `board-request` report of this failure. "
              f"Before the run ends, `board-request` §3–4: search for an open issue for this "
              f"adapter, comment it or offer to file this one; the user decides what leaves "
              f"the machine.\n")


def entries(log):
    out = []
    try:
        with open(log, encoding="utf-8") as fh:
            for line in fh:
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if isinstance(obj, dict):
                    out.append(obj)
    except FileNotFoundError:
        pass
    return out


def last_verified(log):
    """`{adapter: "YYYY-MM-DDTHH:MM:SSZ"}` — the last run of each adapter whose contract HELD.

    An adapter absent from the map has never been verified on this machine: an unknown,
    which is not a green.
    """
    seen = {}
    for e in entries(log):
        if e.get("verified") and e.get("adapter"):
            if e["at"] > seen.get(e["adapter"], ""):
                seen[e["adapter"]] = e["at"]
    return seen


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--log", help="the runs log (default: <workspace>/board-health/runs.jsonl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run an adapter and check its contract")
    r.add_argument("script")
    r.add_argument("args", nargs=argparse.REMAINDER)
    sub.add_parser("last-verified", help="the last verified run of each adapter, as JSON")
    d = sub.add_parser("disclaimers", help="the written refusals crossed since a date, for the scan report")
    d.add_argument("--since", required=True, metavar="YYYY-MM-DDTHH:MM:SSZ",
                   help="when the scan started, in UTC")
    t = sub.add_parser("tab", help="before the first tab on a board: may it be opened? (a publisher's written refusal)")
    t.add_argument("card", help="the card's slug, `shared/boards/<card>.md`")
    t.add_argument("--url", help="the address the tab will open: held against the host's robots.txt (#2347)")
    b = sub.add_parser("browser", help="a browser sweep: check the contract on its FIRST advert (#1398 T6)")
    b.add_argument("card", help="the card's slug, `shared/boards/<card>.md`")
    b.add_argument("--listed", type=int, required=True, help="adverts the list page showed")
    b.add_argument("--title", default="", help="the first advert's title, as read")
    b.add_argument("--url", default="", help="the first advert's address, as read")
    b.add_argument("--text-chars", type=int, default=0, help="the length of its body, as read")
    b.add_argument("--witness", type=int, help="the count the site itself states, if it states one")
    b.add_argument("--status", type=int, help="the HTTP status the page landed on, when not 200")
    b.add_argument("--antibot", action="store_true", help="the page is a challenge, a captcha, a wall")
    b.add_argument("--mismatch", help="in words: what did not behave as the card says")
    b.add_argument("--list-only", action="store_true",
                   help="the card's recipe reads the list and never an advert page (#2472): the first CARD is checked, no body")
    a = p.parse_args(argv)
    if a.cmd == "run":
        script = a.script
        if not os.path.exists(script) and os.path.exists(os.path.join(HERE, script)):
            script = os.path.join(HERE, script)
        return run(script, a.args, log=a.log)
    if a.cmd == "tab":
        return tab(a.card, log=a.log, url=a.url)
    if a.cmd == "browser":
        return browser(a.card, a.listed, a.title, a.url, a.text_chars, a.witness, a.status,
                       a.antibot, a.mismatch, log=a.log, list_only=a.list_only)
    log = a.log or default_log()
    if not log:
        print("no workspace resolved (JOB_HUNT_HOME unset): nothing to read", file=sys.stderr)
        return 3
    if a.cmd == "disclaimers":
        if not re.fullmatch(r"\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\dZ)?", a.since):
            p.error("--since is a UTC date: 2026-12-10 or 2026-12-10T06:00:00Z")
        if not os.path.exists(log):
            print(f"{log} does not exist: no run was recorded, so the refusals crossed are UNKNOWN, "
                  f"not none.", file=sys.stderr)
            return 1
        print(disclaimer_block(disclaimers(log, a.since), a.since))
        off = stopped_block(disclaimers(log, a.since, "stopped"))
        if off:
            print("\n" + off)
        gone = withdrawn_block(disclaimers(log, a.since, "withdrawn"))
        if gone:
            print("\n" + gone)
        cut = partial_block(disclaimers(log, a.since, "partial"))
        if cut:
            print("\n" + cut)
        return 0
    print(json.dumps(last_verified(log), ensure_ascii=False, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
