#!/usr/bin/env python3
"""Response statistics for the applications SENT in a window — #2804, tranche 1.

Reads the ledger and, when it is given, the `evenements` tab exported as CSV. It makes no
request and writes nothing: not the ledger, not the sheet. Every rate leaves as a
numerator AND a denominator, and a measure a source cannot give is NAMED, never shown as 0.

    job_stats.py [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--events CSV] [--recent-days 14]

THE COHORT is the applications whose send date falls in [from, to]: an `applied` row by its
status date, a `rejected` row by its `` `SENT:YYYY-MM-DD` `` marker (the owner's Q98, read
FIRST: the status date of a `rejected` row is the refusal's). **A `rejected` row without the
marker** cannot be placed in a window: it is counted apart and never given an inferred date.
Its refusal is still counted as a refusal if it is in the window. A BACKFILL is only
PROPOSED (`--propose-sent`), from a date in its `Note` prose or from the sheet's
`date_envoi` (`--candidatures`). This script never writes it: the agent writes the marker
after the user says yes.

ANSWERS are read from markers and events only, never from prose: `IV:` (a meeting) and
`OK:` (a positive answer, #2781) in `Note`; `accuse_reception`, `demande_action`,
`entretien` and `refus` in the events. An event naming no single application, or several,
is counted «unattributed» and attached to nothing.

RECENT applications (sent within `--recent-days` of the report day, 14 by default) have
not had time to be answered: the rates are computed on the others, and the recent ones are
shown apart.

Exit codes: 0 · 2 the ledger cannot be read · 4/5 the events file is not there / not that
tab (the events reader's own codes: never read as «no events»).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.normpath(os.path.join(HERE, os.pardir, os.pardir, "job-report", "scripts"))
if REPORT not in sys.path:
    sys.path.insert(0, REPORT)
import _events_reader  # noqa: E402
import _ledger_table  # noqa: E402

JOB_HUNT_HOME = os.environ.get("JOB_HUNT_HOME", os.path.expanduser("~/Documents/job_applications"))
DEFAULT_PIPELINE = os.path.join(JOB_HUNT_HOME, "job-pipeline.md")
RECENT_DAYS = 14

IV_RE = re.compile(r"`IV:(\d{4}-\d{2}-\d{2})\b[^`]*`")
OK_RE = re.compile(r"`OK:(\d{4}-\d{2}-\d{2})\b[^`]*`")
MATCH_RE = re.compile(r"(\d{1,3})\s*%")
ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
MARKER_SPAN_RE = re.compile(r"`[^`]*`")

# The four answers this report counts, and where each can come from.
ANSWERS = {
    "acknowledged": {"events": ("accuse_reception",), "markers": ()},
    "contacted": {"events": ("demande_action",), "markers": ("OK",)},
    "interview": {"events": ("entretien",), "markers": ("IV",)},
    "refused": {"events": ("refus",), "markers": ("REJECTED",)},
}

NOT_IN_TRANCHE_1 = [
    "site confirmations told apart from employer acknowledgements: the events tab has no "
    "sender column, so an `accuse_reception` may be the site's own (tranche 2, the mailbox)",
    "LinkedIn refusals recognised by their template: the events tab has no template column "
    "(tranche 2)",
    "the split by recipient type (agency or direct employer): the ledger does not record it",
]


def day(s):
    return dt.date.fromisoformat(s) if s else None


def site_of(ident):
    """`jobup:<uuid>` → `jobup`; a bare number is a pre-migration LinkedIn row."""
    ident = (ident or "").strip()
    if ":" in ident:
        return ident.split(":", 1)[0]
    return "linkedin" if ident.isdigit() else "unknown"


def band_of(match):
    m = MATCH_RE.search(match or "")
    if not m:
        return "no score"
    n = int(m.group(1))
    return "85 %+" if n >= 85 else "70–84 %" if n >= 70 else "50–69 %" if n >= 50 else "under 50 %"


def rate(num, den):
    return {"num": num, "den": den, "pct": round(100 * num / den, 1) if den else None}


def median_days(values):
    return {"n": len(values), "median_days": statistics.median(values) if values else None}


def load_ledger(path):
    try:
        rows, skipped = _ledger_table.load(path, _ledger_table.HEADER_ALIASES)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - an unreadable ledger is said and leaves with 2
        print(f"error: {path}: {type(e).__name__}: {e}", file=sys.stderr)
        raise SystemExit(2)
    for r in rows:
        _ledger_table.annotate(r)
    return rows, skipped


def load_events(path):
    """`walk()` of the events reader, or its refusal with its own exit code."""
    mod = _events_reader.load("--events")
    try:
        return mod.walk(path)
    except mod.SheetRefused as e:
        print(f"error: --events {path}: {e}", file=sys.stderr)
        raise SystemExit(e.code)


def gaps(dates, start, end):
    """The runs of consecutive days in [start, end] on which no event at all is dated."""
    have, out, run = set(dates), [], None
    d = start
    while d <= end:
        if d not in have:
            run = [d, d] if run is None else [run[0], d]
        elif run:
            out.append(run)
            run = None
        d += dt.timedelta(days=1)
    if run:
        out.append(run)
    return [{"from": a.isoformat(), "to": b.isoformat(), "days": (b - a).days + 1} for a, b in out]


def propose(r, sheet=None):
    """Candidate send dates for a `rejected` row without `SENT:`, each with its source. Never written here.

    From the `Note` prose: every ISO date outside a backticked marker, before the refusal. From the
    sheet: its `date_envoi`, which is written once and never rewritten (`events-sheet.md`)."""
    out = []
    prose = MARKER_SPAN_RE.sub(" ", r.get("note", "") or "")
    for d in sorted(set(ISO_RE.findall(prose))):
        if d < r["date"]:
            out.append({"date": d, "from": "note prose"})
    envoi = ((sheet or {}).get(r.get("id")) or "").strip()[:10]
    if ISO_RE.fullmatch(envoi) and envoi <= r["date"]:
        out.append({"date": envoi, "from": "sheet date_envoi"})
    return out


def load_candidatures(path):
    """`{id: date_envoi}` from the `candidatures` tab exported as CSV; exit 4 unreadable, 5 not that tab."""
    import csv
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {path}: {e}", file=sys.stderr)
        raise SystemExit(4)
    if not rows or not {"id", "date_envoi"} <= set(rows[0]):
        print(f"error: {path}: not the `candidatures` tab (no `id` and `date_envoi` columns)", file=sys.stderr)
        raise SystemExit(5)
    return {x["id"]: x.get("date_envoi") or "" for x in rows}


def compute(rows, ev, start, end, today, recent_days=RECENT_DAYS, sheet=None):
    """Everything the report says, as data. `ev` is `walk()`'s result or None (no source)."""
    window_end = min(end, today)
    by_id = {}
    for e in (ev or {}).get("attributed", []):
        by_id.setdefault(e["candidature_id"], []).append(e)
    known = {r.get("id") for r in rows}

    cohort, lost = [], []
    for r in rows:
        if r.get("kind") in ("applied", "postulé", "postule") and r.get("date"):
            sent = day(r["date"])
            if start <= sent <= end:
                cohort.append((r, sent))
        elif r.get("kind") in ("rejected", "refusé", "refuse") and r.get("date"):
            mark = r.get("sent_marker")
            why = ("two different `SENT:` dates" if r.get("sent_marker_conflict") else
                   "its `SENT:` date is after its refusal" if mark and mark > r["date"] else
                   None if mark else "no `SENT:` marker")
            if why is None:
                sent = day(mark)
                if start <= sent <= end:
                    cohort.append((r, sent))
            elif day(r["date"]) >= start:
                lost.append({"id": r.get("id"), "refused": r["date"], "why": why,
                             "proposals": propose(r, sheet)})

    recent_cut = today - dt.timedelta(days=recent_days)
    settled = [(r, s) for r, s in cohort if s <= recent_cut]
    recent = [(r, s) for r, s in cohort if s > recent_cut]

    def answers(r, sent):
        note = r.get("note", "") or ""
        marks = {"IV": [day(m) for m in IV_RE.findall(note)], "OK": [day(m) for m in OK_RE.findall(note)],
                 "REJECTED": ([day(r["date"])] if r.get("kind") in ("rejected", "refusé", "refuse") else [])}
        evs = by_id.get(r.get("id"), [])
        got = {}
        for name, src in ANSWERS.items():
            when = [day(e["date_evenement"][:10]) for e in evs if e.get("type") in src["events"]]
            for mk in src["markers"]:
                when += marks[mk]
            got[name] = min(when) if when else None
        dated = [day(e["date_evenement"][:10]) for e in evs] + marks["IV"] + marks["OK"] + marks["REJECTED"]
        got["first"] = min(dated) if dated else None
        return got

    out = {"window": {"from": start.isoformat(), "to": end.isoformat(), "report_day": today.isoformat()},
           "sources": {"ledger": True, "events": ev is not None},
           "cohort": {"sent": len(cohort), "settled": len(settled), "recent": len(recent),
                      "recent_days": recent_days,
                      "recent_ids": [r.get("id") for r, _s in recent]},
           "send_date_lost": {"count": len(lost), "rows": lost,
                              "limits": ["the cohort (these rows cannot be placed in the window)",
                                         "the refusal rate", "the send → refusal delay"]
                              if lost else []},
           "not_computable": [], "rates": {}, "delays": {}, "no_news": None, "splits": {}}

    if not ev:
        out["not_computable"].append("acknowledgements, and contacts and refusals from the mailbox: "
                                     "no events file was given (`--events`)")
    out["not_computable"] += NOT_IN_TRANCHE_1

    got = [(r, s, answers(r, s)) for r, s in settled]
    for name, src in ANSWERS.items():
        if not ev and not src["markers"]:
            out["rates"][name] = None
            continue
        out["rates"][name] = rate(sum(1 for _r, _s, a in got if a[name]), len(got))
        out["rates"][name]["from"] = ([*src["markers"]] + (["events"] if ev else []))
    news = sum(1 for _r, _s, a in got if a["first"])
    out["no_news"] = rate(len(got) - news, len(got)) if (ev or got) else None
    out["delays"]["send_to_first_answer"] = median_days([(a["first"] - s).days for _r, s, a in got if a["first"]])
    out["delays"]["send_to_refusal"] = median_days([(a["refused"] - s).days for _r, s, a in got if a["refused"]])

    for key, fn in (("site", lambda r: site_of(r.get("id"))), ("score", lambda r: band_of(r.get("match")))):
        split = {}
        for r, _s, a in got:
            k = fn(r)
            g = split.setdefault(k, {"settled": 0, "answered": 0})
            g["settled"] += 1
            g["answered"] += 1 if a["first"] else 0
        out["splits"][key] = {k: rate(v["answered"], v["settled"]) for k, v in sorted(split.items())}

    if ev is not None:
        in_window = lambda e: e.get("date_evenement") and start <= day(e["date_evenement"][:10]) <= window_end  # noqa: E731
        unattr = [e for e in ev["sans_candidature"] if in_window(e)]
        out["events"] = {
            "read": ev["lus"], "replayed_message_ids": ev["doublons_message_id"],
            "unattributed": {"count": len(unattr),
                             "rows": [{"date": e["date_evenement"][:10], "type": e.get("type"),
                                       "possible": len(e.get("candidats_possibles") or [])} for e in unattr]},
            "undated": len(ev["sans_date_lisible"]),
            "unknown_values": ev["valeurs_inconnues"],
            "below_high_confidence": sum(1 for r, _s in settled for e in by_id.get(r.get("id"), []) if e.get("a_confirmer")),
            "for_ids_not_in_ledger": sorted({e["candidature_id"] for e in ev["attributed"]} - known),
            "gaps": gaps([day(e["date_evenement"][:10]) for e in ev["attributed"] + ev["sans_candidature"]],
                         start, window_end),
        }
    return out


def fmt_rate(name, r):
    if r is None:
        return f"  {name:<14} not computable (see below)"
    if not r["den"]:
        return f"  {name:<14} no rate: 0 settled application(s) in the window"
    return f"  {name:<14} {r['num']} / {r['den']}  ({r['pct']} %)" + (f"   from {', '.join(r['from'])}" if r.get("from") else "")


def text(out):
    w, c = out["window"], out["cohort"]
    lines = [f"Applications sent {w['from']} → {w['to']} (report day {w['report_day']})",
             f"  sent: {c['sent']}   settled: {c['settled']}   recent (≤ {c['recent_days']} days, shown apart): {c['recent']}"]
    if c["recent_ids"]:
        lines.append("  recent: " + ", ".join(c["recent_ids"]))
    lines.append("")
    lines.append("Rates on the settled applications (numerator / denominator):")
    for name in ANSWERS:
        lines.append(fmt_rate(name, out["rates"][name]))
    lines.append(fmt_rate("no news", out["no_news"]))
    d = out["delays"]
    lines.append("")
    lines.append("Delays (median, in days, each over its own n):")
    f = d["send_to_first_answer"]
    lines.append(f"  send → first answer: {f['median_days']} (n = {f['n']})" if f["n"] else "  send → first answer: no answered application")
    r = d["send_to_refusal"]
    lines.append("  send → refusal: not computable (no events file)" if r is None else
                 f"  send → refusal: {r['median_days']} (n = {r['n']})" if r["n"] else "  send → refusal: no refusal in the events")
    for key, split in out["splits"].items():
        if split:
            lines.append("")
            lines.append(f"Answered at least once, by {key}:")
            lines += [f"  {k:<14} {v['num']} / {v['den']}" for k, v in split.items()]
    s = out["send_date_lost"]
    if s["count"]:
        lines.append("")
        lines.append(f"! {s['count']} refused row(s) have lost their send date (refused on or after {w['from']}): "
                     + ", ".join(f"{x['id']} ({x['why']})" for x in s["rows"]))
        lines.append("  not placed in the window, no date inferred. This limits: " + "; ".join(s["limits"]) + ".")
        if out.get("propose_sent"):
            lines.append("  Proposed `SENT:` dates — written only if the user says yes, never by this script:")
            for x in s["rows"]:
                p = "; ".join(f"{q['date']} ({q['from']})" for q in x["proposals"]) or "none found: ask the user"
                lines.append(f"    {x['id']}: {p}")
    e = out.get("events")
    if e:
        lines.append("")
        lines.append(f"Events: {e['read']} row(s) read, {e['replayed_message_ids']} replayed message_id(s) counted once")
        if e["unattributed"]["count"]:
            lines.append(f"! {e['unattributed']['count']} event(s) in the window name no single application: counted apart, attached to nothing")
        if e["below_high_confidence"]:
            lines.append(f"! {e['below_high_confidence']} event(s) used above are below `haute` confidence: proposals, not facts")
        if e["undated"]:
            lines.append(f"! {e['undated']} event(s) carry no readable date")
        for u in e["unknown_values"]:
            lines.append(f"! value the contract does not declare: {u}")
        for i in e["for_ids_not_in_ledger"]:
            lines.append(f"! an event names {i}, which this ledger does not hold")
        if e["gaps"]:
            lines.append("! days in the window with no event at all (did the mailbox agent run?):")
            lines += [f"    {g['from']} → {g['to']} ({g['days']} day(s))" for g in e["gaps"]]
    lines.append("")
    lines.append("Not computed here:")
    lines += [f"  - {n}" for n in out["not_computable"]]
    return "\n".join(lines)


def main(argv=None):
    today = dt.date.today()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="start", help="YYYY-MM-DD, default the 1st of the current month")
    ap.add_argument("--to", dest="end", help="YYYY-MM-DD, default today")
    ap.add_argument("--file", default=DEFAULT_PIPELINE)
    ap.add_argument("--events", help="the `evenements` tab as CSV; without it the mailbox measures are named, not counted")
    ap.add_argument("--recent-days", type=int, default=RECENT_DAYS,
                    help=f"applications younger than this are shown apart (default {RECENT_DAYS})")
    ap.add_argument("--candidatures", help="the `candidatures` tab as CSV: its `date_envoi` is offered as a `SENT:` proposal")
    ap.add_argument("--propose-sent", action="store_true",
                    help="list a proposed `SENT:` date for each refused row without one (written by nobody here)")
    ap.add_argument("--today", help="YYYY-MM-DD, for testing")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    a = ap.parse_args(argv)
    try:
        today = day(a.today) if a.today else today
        start = day(a.start) if a.start else today.replace(day=1)
        end = day(a.end) if a.end else today
    except ValueError as e:
        ap.error(str(e))
    if start > end:
        ap.error(f"--from {start} is after --to {end}")
    rows, skipped = load_ledger(a.file)
    for line in _ledger_table.skipped_lines(skipped):
        print(line, file=sys.stderr)
    ev = load_events(a.events) if a.events else None
    sheet = load_candidatures(a.candidatures) if a.candidatures else None
    out = compute(rows, ev, start, end, today, a.recent_days, sheet)
    out["propose_sent"] = bool(a.propose_sent)
    if a.format == "json":
        # DATA, read by a parent process: pure ASCII, so no console code page can break or garble it (#1166).
        print(json.dumps(out, ensure_ascii=True, indent=1))
    else:
        say(text(out))
    return 0


def say(s):
    """The text report is read by a HUMAN: printed as is, and only if this console cannot encode it (cp1252 on
    Windows, #1166) is each unencodable character replaced — a degraded line, never a traceback."""
    try:
        print(s)
    except UnicodeEncodeError:
        enc = sys.stdout.encoding or "ascii"
        sys.stdout.write(s.encode(enc, "replace").decode(enc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
