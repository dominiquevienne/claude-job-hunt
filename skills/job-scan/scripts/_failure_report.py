#!/usr/bin/env python3
"""The `board-request` report of a failed run, written IN THE SAME RUN — #1398, third tranche.

**WHY THIS EXISTS.** `skills/job-scan/SKILL.md` already said « invoke `board-request` when a
board with an adapter fails to sweep », and six daily scans of a broken jobup did not (#1390).
The owner, 2026-12-02, on who files: « même protocole que boardrequest » — and that protocol's
step 3 is the part that guarantees nothing is silent: **the local report is written always,
and in the turn**. So `checked_run.py` calls `write()` on every run that ends in a class, and
the file exists whether or not anyone reads the prose.

**WHAT IT WRITES** — `skills/board-request/SKILL.md` §2b's template, filled from what the run
and the runs log know, never from a guess:

- `<workspace>/board-requests/<adapter>-broken-<YYYY-MM-DD>.md` for a class whose issue kind
  is a board failure, `finding-<adapter>-<YYYY-MM-DD>.md` for one whose kind is a finding
  (`route_closed`, `method_stale`) — the two names §3 gives;
- the class, its code, its action and who decides; the date of the FIRST failure of the
  current streak, the number of failing runs in it, and the last run that HELD (« Last known
  working »), all read from `runs.jsonl`;
- the plugin version from the manifest that ran (§2b: « from the code that actually ran »);
- the child's own words (the tail of its stderr) and the command it was given.

**A DATED REPORT IS NEVER OVERWRITTEN** (§3). A second failing run on the same day appends one
line under `## Runs` and changes nothing above it; a failure on another day is another file,
because each break has its own window.

**WHAT IT DOES NOT DO, and why.** It does not search GitHub and it does not file. §3–4 make
the duplicate search and the submission the user's, under their own GitHub identity, after
they have seen the title and the body — so the report carries the exact search command and
the proposed title, and the privacy warning, and `board-request` §4 takes it from there.
"""
import importlib.util
import os

from _contract import CLASSES

_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
REPO = "dominiquevienne/claude-job-hunt"
_FINDING = "finding"
_TAIL = 20


def plugin_version():
    """The version in the manifest of the code that ran, or `"unknown"` — never the repository's guess."""
    path = os.path.join(_ROOT, "bin", "version-check.py")
    try:
        spec = importlib.util.spec_from_file_location("_version_check", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.installed() or "unknown"
    except Exception:  # noqa: BLE001 - a missing version is written as unknown, not invented
        return "unknown"


def streak(entries, adapter):
    """`(first_failure_at, failing_runs, last_held_at)` for `adapter`, from the runs log.

    The streak is every run with a class since the last run that HELD. Unverified runs (9) and
    runs that were not sweeps neither break it nor extend it: they said nothing about it.
    """
    first, count, held = None, 0, None
    for e in entries:
        if e.get("adapter") != adapter:
            continue
        if e.get("verified"):
            first, count, held = None, 0, e.get("at")
        elif e.get("class"):
            count += 1
            first = first or e.get("at")
    return first, count, held


def path_for(workspace, adapter, classe, day):
    kind = CLASSES[classe][3]
    name = (f"finding-{adapter}-{day}.md" if kind == _FINDING else f"{adapter}-broken-{day}.md")
    return os.path.join(workspace, "board-requests", name)


def title_for(adapter, classe, site=None):
    board = f"{adapter} ({site})" if site else adapter
    if CLASSES[classe][3] == _FINDING:
        return f"{board}: {classe.replace('_', ' ')} — the route no longer behaves as its card says"
    return f"Board broken: {board} — {classe.replace('_', ' ')}"


def _run_line(entry):
    who = ("browser, first advert" if entry.get("route") == "browser"
           else f"the adapter exited {entry['child_exit']}")
    return (f"- {entry['at']} · class `{entry['class']}` (exit {entry['exit']}) · {who} · "
            f"{entry['records']} record(s)"
            + (f" · empty everywhere: {', '.join(entry['empty_fields'])}" if entry.get("empty_fields") else "")
            + "\n")


def write(workspace, entry, entries, stderr, argv):
    """Write (or extend) the report of the failed run `entry`; return its path.

    `entries` is the runs log INCLUDING `entry`. Raises `OSError` when the file cannot be
    written — the caller says so; a report that silently failed to write is the defect itself.
    """
    classe = entry["class"]
    num, action, decider, kind = CLASSES[classe]
    day = entry["at"][:10]
    path = path_for(workspace, entry["adapter"], classe, day)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(_run_line(entry))
        return path
    first, count, held = streak(entries, entry["adapter"])
    version = plugin_version()
    tail = "\n".join((stderr or "").rstrip().splitlines()[-_TAIL:]) or "(nothing on stderr)"
    board = entry["adapter"] + (f" · site `{entry['site']}`" if entry.get("site") else "")
    label = "board-request, bug" if kind != _FINDING else "board-request"
    heading = (f"Board adapter broken — {board}" if kind != _FINDING
               else title_for(entry["adapter"], classe, entry.get("site")))
    if entry.get("route") == "browser":
        card = entry["adapter"][:-len(".browser")]
        target = f"browser route of the card `shared/boards/{card}.md`"
        ran = f"The browser sweep of `{card}`, checked on its first advert,"
        basis = "what the session reported it saw on the list and that advert"
        command = f"checked_run.py browser {card} …   (the session's observation: {stderr})"
        whose = "session's"
    else:
        target = f"adapter script `skills/job-scan/scripts/{entry['adapter']}.py`"
        ran = f"`{entry['adapter']}.py {entry['command'] or ''}` exited {entry['child_exit']}"
        basis = "the run's own exit code and words"
        command = f"{entry['adapter']}.py {' '.join(argv)}"
        whose = "adapter's own"
    body = f"""# {heading}

- **Board:** {board} · {target}
- **Plugin version:** {version}
- **Observed:** {day}
- **Last known working:** {held or "unknown — no run of this adapter has held its contract on this machine"}
- **Class (#1398):** `{classe}` — exit {num}. A class is a hypothesis, not a verdict.
- **Action:** {action}. **Decides:** {decider}. **Issue kind:** {kind}.
- **This streak:** first failure {first or entry['at']}, {count or 1} failing run(s) since the last run that held.

## Symptom

{ran} with {entry['records']} record(s)
{("and these contract fields empty on every record: " + ", ".join(entry['empty_fields'])) if entry.get('empty_fields') else "on stdout"}.
The launcher (`checked_run.py`) classed it `{classe}` from {basis}.

## Where it broke

not determined — written by the launcher from the run's output, before anyone looked.

## What changed on the site

not determined.

## Evidence

The command as it ran (**it carries the user's search terms — offer to reduce it to its shape
before filing**):

```
{command}
```

The {whose} words, last {_TAIL} lines (**check them for session identifiers or a
profile name before anything leaves the machine**):

```
{tail}
```

## Workaround applied for this user

none — the sweep went on with the other boards.

## Before filing (`board-request` §3–4)

```bash
gh issue list --repo {REPO} --state all --search "{entry['adapter']} in:title" 2>/dev/null
```

An open issue for the same symptom is COMMENTED with this report's dates, never doubled.
Proposed title: `{title_for(entry['adapter'], classe, entry.get('site'))}` · labels: {label}.
Filing is offered to the user, under their own GitHub identity, after they have seen this.

## Runs

{_run_line(entry)}"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)
    return path
