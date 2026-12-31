#!/usr/bin/env python3
"""The daily report of open board failures, and the owner's answers — #1398, fourth tranche.

    python3 "$S/board_health.py" report                     # writes and prints today's report
    python3 "$S/board_health.py" answer --adapter jobup --until 2026-12-10 --verbatim "revoir le 10.12"
    python3 "$S/board_health.py" answer --adapter jobup --action --verbatim "corriger le lecteur"

**WHY THIS EXISTS.** The owner, 2026-12-02: « les pannes présumées passagères doivent m'être
remontées tous les jours. Je répondrai à chacune (délai dans le temps ou action à
entreprendre) », the channel being the pilot's morning report — and a report the pilot
READS, never one it recomposes from memory. So this file computes it, from two append logs
in the workspace, and writes it to `board-health/report-<YYYY-MM-DD>.md`:

- `runs.jsonl`, written by `checked_run.py` on every launch (#1398 T2);
- `answers.jsonl`, written by `answer` here: the owner's answer, VERBATIM and dated. Posting
  it on the issue as well is the pilot's (#1398: « consignée verbatim et datée sur l'issue »).

**WHAT IS OPEN.** An adapter whose last telling run — one that held, or one that ended in a
class — ended in a class. A run that was not a sweep, or that did not happen here (9), tells
nothing and moves nothing. A later run that held CLOSES the failure: the return to green,
measured, never the silence.

**THE RULES, each tested on simulated failures, dates included:**

- a failure presumed transient (`TRANSIENT`) is in every day's report, with no threshold;
- an owner's DELAY (« revoir le JJ.MM ») takes it out of the report until that day, and on
  that day it comes back by itself, marked as such — a delay is not a silence, so the report
  still prints how many failures are under a delay and until when;
- an owner's ACTION keeps it in the report, with the action, until a run holds;
- a failure with no answer stays, marked « sans réponse depuis N jours »;
- an answer given to an EARLIER episode of the same adapter does not answer this one;
- a board that alternates keeps its history: the report prints the failing runs of all time
  and the number of returns to failure after a green, « un signal en soi, pas un bruit ».

**A SCRIPT REFUSED WHILE ITS TAB WORKS IS NOT AN OUTAGE** (the owner, 2026-12-24, « d'accord »):
an `access_refused` episode on a board's script route, when the same board's `.browser` route has
a verified run within `BROWSER_OK_DAYS` days of the report day, is listed apart as « script
refused, browser OK (last verified <date>) ». Past that, with no verified tab run, it is an
outage again. HiringCafe CH: the script challenged since 15.09 (#1404), the tab verified.

**A LIST SERVED FROM CACHE, WARNED, WHILE ITS TAB WORKS THE SAME DAY IS NOT AN OUTAGE** (the owner,
2026-12-31, Q106 « 1.a. », #3000): an open episode whose every failing run is a stale-cache run — exit 5
(`EXIT_STALE`, classed `partial_degradation`), a cached page older than `MAX_AGE` in its `page_ages` (so
the stale warning was printed), and a browser route named in its `fresh_route` — is listed apart as
« page en cache, onglet OK (<date>) » when every site it failed on has a verified `<site>.browser` run ON
THE REPORT DAY. A site whose stale run names no browser route (jobs-ch, 31.12) keeps the episode in the
report; so does a single failing run of another kind, and so does a day with no verified tab.

The failures not presumed transient (a structure change, a refusal…) are in the report too,
in their own section: their action is a code fix or an owner's decision, but the owner's
rule is that none is silent.
"""
import argparse
import datetime as _dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import _console  # noqa: F401,E402  (patches argparse's writer -- see #1166)
from _contract import CLASSES  # noqa: E402
from _cache_age import MAX_AGE  # noqa: E402

# The classes whose action is « wait and retry »: the table of #1398, row « Serveur en panne ».
TRANSIENT = ("server_down",)
# A refused script whose tab route held within this many days is not an outage (owner, 2026-12-24).
BROWSER_OK_DAYS = 7
# The adapters' own exit for «the rows are good, the list is not today's» (#2102, `checked_run.EXIT_STALE`).
EXIT_STALE = 5


def _read(path):
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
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


def _day(stamp):
    return _dt.date.fromisoformat(stamp[:10])


def failures(runs):
    """`{adapter: state}` for every adapter whose last telling run ended in a class."""
    state = {}
    for e in runs:
        a = e.get("adapter")
        if not a:
            continue
        s = state.setdefault(a, {"adapter": a, "open": False, "first": None, "streak": 0,
                                 "all_time": 0, "relapses": 0, "last_held": None,
                                 "classes": [], "last": None, "site": None, "ever_held": False,
                                 "fails": []})
        if e.get("withdrawn"):     # #2273, Q96: the owner's withdrawal ends an episode; it is not a failure
            s.update(open=False, first=None, streak=0, classes=[], fails=[])
        elif e.get("verified"):
            s.update(open=False, first=None, streak=0, classes=[], fails=[], last_held=e["at"], ever_held=True)
        elif e.get("class"):
            if not s["open"] and s["ever_held"]:
                s["relapses"] += 1
            s["open"] = True
            s["first"] = s["first"] or e["at"]
            s["streak"] += 1
            s["all_time"] += 1
            s["last"] = e["at"]
            s["site"] = e.get("site")
            s["fails"].append(e)
            if e["class"] not in s["classes"]:
                s["classes"].append(e["class"])
    return {a: s for a, s in state.items() if s["open"]}


def withdrawn(runs):
    """`{adapter: (line, at)}` for every adapter whose LAST run met the owner's withdrawal (Q96)."""
    last = {}
    for e in runs:
        if e.get("adapter"):
            last[e["adapter"]] = e
    return {a: ((e.get("withdrawn") or [""])[0], e["at"]) for a, e in sorted(last.items()) if e.get("withdrawn")}


def answer_for(answers, adapter, since):
    """The owner's latest answer to THIS episode (given on or after its first failure), or None."""
    mine = [x for x in answers if x.get("adapter") == adapter and x.get("at", "") >= since[:10]]
    return mine[-1] if mine else None


def browser_ok(runs, today):
    """`{script adapter: last verified tab run}` for every open `access_refused`-only episode of a script
    route whose `<adapter>.browser` route held within `BROWSER_OK_DAYS` days of `today`."""
    held = {}
    for e in runs:
        a = e.get("adapter") or ""
        if a.endswith(".browser") and e.get("verified") and e.get("at"):
            held[a] = max(held.get(a, ""), e["at"])
    out = {}
    for a, s in failures(runs).items():
        last = held.get(a + ".browser")
        if (not a.endswith(".browser") and s["classes"] == ["access_refused"] and last
                and 0 <= (today - _day(last)).days <= BROWSER_OK_DAYS):
            out[a] = last
    return out


def stale_warned(e):
    """Whether a failing run is a list served from cache, said so, with a browser route named (Q106)."""
    route = e.get("fresh_route") or {}
    old = any(p.get("cached") and isinstance(p.get("age_s"), (int, float)) and p["age_s"] > MAX_AGE
              for h in (e.get("page_ages") or []) for p in (h.get("pages") or []))
    return (e.get("child_exit") == EXIT_STALE and e.get("class") == "partial_degradation" and old
            and bool(route.get("browser")) and route.get("site") == e.get("site"))


def cache_ok(runs, today):
    """`{adapter: (sites, last verified tab run that day)}` for every open episode made only of warned stale-cache
    runs whose every site has a verified `<site>.browser` run on `today` (owner, Q106, 2026-12-31)."""
    held = {}
    for e in runs:
        a = e.get("adapter") or ""
        if a.endswith(".browser") and e.get("verified") and e.get("at") and _day(e["at"]) == today:
            held[a] = max(held.get(a, ""), e["at"])
    out = {}
    for a, s in failures(runs).items():
        if a.endswith(".browser") or not all(stale_warned(f) for f in s["fails"]):   # an open episode has one
            continue
        sites = sorted({f.get("site") for f in s["fails"]})
        tabs = [held.get(f"{site}.browser") for site in sites]
        if all(tabs):
            out[a] = (sites, max(tabs))
    return out


def build(runs, answers, today):
    """`(transient, others, delayed)` — the report's three parts, as lists of dicts. A refused script whose
    tab held (`browser_ok`), and a warned stale list whose tab held that day (`cache_ok`), are in none of them."""
    transient, others, delayed = [], [], []
    covered = set(browser_ok(runs, today)) | set(cache_ok(runs, today))
    for a, s in sorted(failures(runs).items()):
        if a in covered:
            continue
        ans = answer_for(answers, a, s["first"])
        item = dict(s, answer=ans, came_back=None, silent_days=None)
        if ans and ans.get("until"):
            until = _dt.date.fromisoformat(ans["until"])
            if until > today:
                delayed.append(item)
                continue
            item["came_back"] = ans["until"]
        if ans is None or item["came_back"]:
            item["silent_days"] = (today - _day(s["first"])).days if ans is None else None
        (transient if any(c in TRANSIENT for c in s["classes"]) else others).append(item)
    return transient, others, delayed


def _line(it):
    classes = ", ".join(f"`{c}` ({CLASSES[c][0]})" for c in it["classes"])
    board = it["adapter"] + (f" · {it['site']}" if it.get("site") else "")
    parts = [f"- **{board}** — {classes} ; premier échec {it['first'][:10]}, "
             f"{it['streak']} passage(s) en échec depuis, dernier {it['last'][:10]} ; "
             f"dernier succès {it['last_held'][:10] if it['last_held'] else 'jamais vérifié ici'}"]
    if it["all_time"] > it["streak"] or it["relapses"]:
        parts.append(f" ; {it['all_time']} échecs cumulés, {it['relapses']} rechute(s) après un vert")
    ans = it.get("answer")
    if it.get("came_back"):
        parts.append(f" ; **délai échu le {it['came_back']}** (« {ans['verbatim']} », {ans['at'][:10]})")
    elif ans and ans.get("action"):
        parts.append(f" ; action décidée le {ans['at'][:10]} : « {ans['verbatim']} »")
    if it.get("silent_days") is not None:
        parts.append(f" ; **sans réponse depuis {it['silent_days']} jour(s)**")
    return "".join(parts) + "\n"


def render(transient, others, delayed, today, gone=None, browser_ok_ones=None, cache_ok_ones=None):
    out = [f"# Relevé des pannes de boards — {today.isoformat()}\n\n",
           "Calculé par `board_health.py report` sur `runs.jsonl` et `answers.jsonl` ; "
           "à lire tel quel, jamais à recomposer (#1398).\n\n",
           f"## Pannes présumées passagères — réponse du propriétaire attendue ({len(transient)})\n\n"]
    out += [_line(i) for i in transient] or ["Aucune.\n"]
    out += [f"\n## Autres pannes ouvertes ({len(others)})\n\n"]
    out += [_line(i) for i in others] or ["Aucune.\n"]
    out += [f"\n## Sous délai du propriétaire, hors relevé jusqu'à l'échéance ({len(delayed)})\n\n"]
    out += [f"- {i['adapter']} jusqu'au {i['answer']['until']}\n" for i in delayed] or ["Aucune.\n"]
    ok = browser_ok_ones or {}
    out += [f"\n## Script refusé, onglet vérifié — pas une panne ({len(ok)})\n\n"]
    out += [f"- **{a}** — script refused, browser OK (last verified {last[:10]})\n"
            for a, last in sorted(ok.items())] or ["Aucune.\n"]
    cached = cache_ok_ones or {}
    out += [f"\n## Page en cache avertie, onglet vérifié le jour même — pas une panne (Q106) ({len(cached)})\n\n"]
    out += [f"- **{a} · {', '.join(sites)}** — page en cache, onglet OK ({last[:10]})\n"
            for a, (sites, last) in sorted(cached.items())] or ["Aucune.\n"]
    if gone:
        out += [f"\n## Retirés par le propriétaire (Q96) — ni panne ni relevé ({len(gone)})\n\n"]
        out += [f"- **{a}** — withdrawn (Q96), dernier passage {at[:10]} : {line}\n" for a, (line, at) in gone.items()]
    return "".join(out)


def workspace_dir(explicit=None):
    if explicit:
        return explicit
    try:
        from _secrets import _workspace
        return _workspace()
    except Exception:  # noqa: BLE001 - said, never invented
        return os.environ.get("JOB_HUNT_HOME")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--workspace", help="the workspace (default: resolved as the files are)")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report", help="write and print today's report")
    r.add_argument("--today", help="YYYY-MM-DD (default: today, UTC)")
    a = sub.add_parser("answer", help="record the owner's answer to one adapter's failure, verbatim")
    a.add_argument("--adapter", required=True)
    a.add_argument("--verbatim", required=True, help="the owner's own words")
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--until", help="a delay: YYYY-MM-DD, when the failure comes back to the report")
    g.add_argument("--action", action="store_true", help="an action to take, kept in the report")
    a.add_argument("--today", help=argparse.SUPPRESS)
    o = p.parse_args(argv)
    ws = workspace_dir(o.workspace)
    if not ws:
        print("no workspace resolved (JOB_HUNT_HOME unset): nothing to read or write", file=sys.stderr)
        return 3
    health = os.path.join(ws, "board-health")
    today = (_dt.date.fromisoformat(o.today) if o.today
             else _dt.datetime.now(_dt.timezone.utc).date())
    if o.cmd == "answer":
        if o.until:
            _dt.date.fromisoformat(o.until)
        os.makedirs(health, exist_ok=True)
        rec = {"at": today.isoformat(), "adapter": o.adapter, "verbatim": o.verbatim,
               "until": o.until, "action": bool(o.action)}
        with open(os.path.join(health, "answers.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps(rec, ensure_ascii=False))
        return 0
    runs = _read(os.path.join(health, "runs.jsonl"))
    text = render(*build(runs, _read(os.path.join(health, "answers.jsonl")), today), today, withdrawn(runs),
                  browser_ok_ones=browser_ok(runs, today), cache_ok_ones=cache_ok(runs, today))
    os.makedirs(health, exist_ok=True)
    path = os.path.join(health, f"report-{today.isoformat()}.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    print(f"\n({path})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
