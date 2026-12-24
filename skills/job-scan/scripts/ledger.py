#!/usr/bin/env python3
"""Read only what the decision needs out of `job-pipeline.md`.

**Issue #77 asked whether the ledger should be split by month. Measured, the
answer is no — it should stop being read whole.**

MEASURED ON ONE REAL LEDGER, 2026-09-02:

    job-pipeline.md ........ 499 320 bytes   2 926 lines
      header ...............  14 426   (3 %)
      ## Ads ............... 283 918  (57 %)    474 ad rows
      ## Log ............... 200 976  (40 %)  2 233 lines

    inside ## Ads, by column:
      Note ................. 211 892 bytes — **78.5 %** of all cell content
      Role .................  16 895
      ID ...................  11 921
      everything else ......  25 000 or so

    status: discarded 314 · no-go 91 · applied 46 · todo 17 · rejected 6
            → closed 411 of 474 = 87 %

**The step that reads this file does so to build one thing: the exclusion set,
the ids never to propose again.** That needs `ID` and `Status`, which is
**16 531 bytes — 3.3 % of the file.** The other 96.7 % is read into context on
every scan and decides nothing: `## Log` is a history nothing consults, and
`Note` is prose written for the person, never parsed.

So the fix is not a new file layout. **It is to stop reading 96.7 % of one.**
No format change, no migration, no new file — and `shared/pipeline-format.md`
stays the contract it is.

WHY A SCRIPT AND NOT AN `awk` ONE-LINER: **ten of the 474 rows contain `\\|`,
an escaped pipe inside a cell.** Splitting a row on `|` mis-aligns exactly
those ten and silently shifts every column after the escape — it produced a
row whose status read `42` while writing this. A ledger tool that corrupts 2 %
of rows without saying so is worse than no tool, and this is precisely the risk
the issue names for any migration.

    ledger.py index                 id, status and match — the exclusion set
    ledger.py rows --status todo    the full rows a run will edit in place
    ledger.py count                 rows and section sizes
    ledger.py verify --before N     refuse a write that lost a row, or a row
                                    whose cells no longer line up
    ledger.py escape <text>         imported text, made safe for a cell
    ledger.py row '<json>'          a whole row, every cell escaped, in the
                                    ledger's own column order
    ledger.py prior --ids A,B --recipient '<Company>'
                                    the advice for a duplicate of a post already
                                    applied to (#2781): every linked row is read

WHY THE LAST TWO — issue #200. **A `|` in imported text is a column break
the moment it is written into a cell**, and nothing that composes a row —
an ad title, an employer, an e-mail subject copied into `Note` — was
escaping it. *"Antaes | Meeting confirmation"* pasted into a note gave a
row of ten cells; it fell after `Status`, so the status survived **by
chance**. Before `Status` it shifts the status, and #77 says what that
costs: an ad proposed again, or one buried, silently. **Escape at the
write, not at the read**: repairing broken rows after the fact only moves
the next incident, and the next may fall on the other side of `Status`.

Exit codes: 2 unreadable, 5 a row count that went down, 6 a row whose
cells do not line up with the header.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import os
import re
import sys
from _cards import canonical_id
from _invisible import visible

DEFAULT = os.path.join(
    os.environ.get("JOB_HUNT_HOME",
                   os.path.expanduser("~/Documents/job_applications")),
    "job-pipeline.md")
SEP = re.compile(r"^\|[\s:|-]+\|$")


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[ledger] {msg}", file=sys.stderr)


def escape(text):
    """Imported text, made safe to sit in one cell. **The single function
    every writer goes through**, and the reason it lives here: `cells()`
    below is the reader, and the two must agree on what an escaped pipe is.

    - `|` becomes `\\|` — unless it already is one, so escaping twice is
      escaping once;
    - a line break becomes a space — a newline inside a cell ends the row
      just as surely as a bare pipe splits it;
    - a character that prints as nothing (U+200B, U+2060, U+FEFF; U+200C and
      U+200D between Latin letters) is removed (#2824): «A\u200bc\u200bc…»
      prints «Accountant» and matches nothing typed. No adapter is spared,
      since every row is written through here.
    """
    text = re.sub(r"[\r\n]+", " ", visible(text or ""))
    return re.sub(r"(?<!\\)\|", r"\\|", text).strip()


def row(values, cols):
    """One markdown row from `{column: text}`, in the ledger's own column
    order, **every cell escaped** — the composition point a writer calls
    instead of joining strings with `|` by hand. A column the caller did
    not name is `—`."""
    return "| " + " | ".join(escape(str(values.get(c, "—") or "—"))
                             for c in cols) + " |"


def cells(line):
    """Split a markdown row on real column breaks only.

    **`\\|` is an escaped pipe, not a break.** Ten rows of 474 carry one, and a
    naive split shifts every column after it — the kind of corruption that
    reads as data rather than as an error.
    """
    holed = line.replace("\\|", "\x00")
    return [c.replace("\x00", "\\|").strip() for c in holed.strip("|").split("|")]


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as e:
        die(f"{path}: {e}")


def ads_table(text, path):
    m = re.search(r"^## Ads\s*$", text, re.M)
    if not m:
        die(f"{path} has no `## Ads` heading — is this a job-pipeline.md?")
    end = re.search(r"^## (?!Ads)", text[m.start() + 1:], re.M)
    seg = text[m.start(): m.start() + 1 + end.start()] if end else text[m.start():]
    lines = [l for l in seg.split("\n") if l.startswith("|")]
    if not lines:
        die(f"{path}: `## Ads` carries no table row. **This is a reading "
            f"failure or an empty ledger, and they are not the same** — the "
            f"section is {len(seg)} characters long.")
    cols = cells(lines[0])
    rows = [l for l in lines[1:] if not SEP.match(l)]
    return cols, rows


def ragged_rows(cols, rows):
    """`[(position, id_cell, cell_count)]` for every row whose cells do not
    line up with the header — the rows whose status cannot be trusted."""
    out = []
    for i, r in enumerate(rows, 1):
        c = cells(r)
        if len(c) != len(cols):
            out.append((i, c[0] if c else "", len(c)))
    return out


def parsed(cols, rows, path):
    out = [dict(zip(cols, cells(r))) for r in rows]
    ragged = ragged_rows(cols, rows)
    if ragged:
        # Loud, because a shifted row means a wrong status, and a wrong status
        # means an ad proposed again or one silently buried.
        note(f"{len(ragged)} of {len(rows)} row(s) do not have {len(cols)} "
             f"cells. Their columns are shifted and their status cannot be "
             f"trusted — fix the table before relying on this index. ({path})")
        for i, ident, n in ragged[:10]:
            note(f"  row {i} ({ident}): {n} cells")
    return out


def status_of(row):
    """`applied 2026-09-01` → `applied`. The vocabulary is fixed and English."""
    s = (row.get("Status") or "").strip()
    return s.split()[0].lower() if s else ""


OK_RE = re.compile(r"`OK:(\d{4}-\d{2}-\d{2})\b[^`]*`")
IV_RE = re.compile(r"`IV:(\d{4}-\d{2}-\d{2})\b[^`]*`")
SENT_RE = re.compile(r"^(?:applied|rejected)\s+(\d{4}-\d{2}-\d{2})\b", re.I)


def recipient_key(company):
    """The form two `Company` cells are compared in: case, spacing and punctuation folded."""
    return re.sub(r"[\W_]+", " ", visible(company or "").casefold()).strip()


def prior_advice(rows, recipient):
    """#2781: what to advise for an ad that duplicates a post already applied to.

    `rows` are the ledger rows of that post, ALL of them (the caller links them: a
    `duplicate_of`, or the same company and a comparable role); `recipient` is the new
    ad's `Company`. A positive answer is an `OK:` marker (an invitation, a request for
    more, an offer; never an automatic acknowledgement) or an `IV:` one (a meeting
    happened). `rejected` is a refusal. Nothing else in the row is read as an answer."""
    apps, nogo = [], []
    for d in rows:
        st, ident = status_of(d), d.get("ID", "")
        if st == "no-go":
            nogo.append(ident)
            continue
        if st not in ("applied", "rejected"):
            continue
        whole = " ".join(str(v) for v in d.values())
        ok, iv = OK_RE.search(whole), IV_RE.search(whole)
        sent = SENT_RE.match((d.get("Status") or "").strip())
        answer = ("positive" if (ok or iv) else "refused" if st == "rejected" else "none")
        apps.append({"id": ident, "recipient": d.get("Company", ""), "status": d.get("Status", ""),
                     "sent": sent.group(1) if sent and st == "applied" else None,
                     "answer": answer,
                     "answered": (ok or iv).group(1) if (ok or iv) else None})
    out = {"recipient": recipient, "applications": apps}
    mine = recipient_key(recipient)
    if nogo:
        out.update(advice="keep-no-go", ids=nogo,
                   why="the user decided not to apply to this post; a no-go is not reopened")
    elif not apps:
        out.update(advice="no-application",
                   why="no linked row was sent: the ordinary duplicate rule applies")
    elif any(recipient_key(x["recipient"]) == mine for x in apps):
        out.update(advice="same-recipient",
                   why="this recipient already has the application: the new id stays discarded")
    elif any(x["answer"] == "positive" for x in apps):
        out.update(advice="do-not-advise",
                   positive_from=[x["recipient"] for x in apps if x["answer"] == "positive"],
                   why="a recipient answered positively: name it, and do not advise a second application")
    else:
        out.update(advice="apply",
                   why="no recipient answered positively; advise applying, and asking the client's "
                       "name before the file is passed on: two intermediaries may present the same "
                       "person to the same client")
    return out


def cmd_prior(a):
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    data = parsed(cols, rows, a.file)
    wanted = [i.strip() for i in a.ids.split(",") if i.strip()]
    forms = {canonical_id(i): i for i in wanted}
    found = [d for d in data if d.get("ID") in wanted or canonical_id(d.get("ID", "")) in forms]
    seen = {d.get("ID") for d in found} | {canonical_id(d.get("ID", "")) for d in found}
    missing = [i for i in wanted if i not in seen and canonical_id(i) not in seen]
    out = prior_advice(found, a.recipient)
    if missing:
        out["not_found"] = missing
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if not found:
        die(f"none of {', '.join(wanted)} is a row of {a.file}: nothing to advise on.", code=1)


def cmd_index(a):
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    data = parsed(cols, rows, a.file)
    closed = {"applied", "rejected", "no-go", "discarded"}
    kept = 0
    for d in data:
        st = status_of(d)
        if a.excluded_only and st not in closed:
            continue
        ident = d.get("ID", "")
        rec = {"id": ident, "status": st, "match": d.get("Match", "")}
        canon = canonical_id(ident)
        if canon != ident:
            rec["canonical"] = canon      # #592: the folded form a reader compares against, when it differs
        print(json.dumps(rec, ensure_ascii=False))
        kept += 1
    whole = len(text.encode())
    note(f"{kept} row(s) of {len(rows)}. The ledger is {whole} bytes; this "
         f"index is what the exclusion set actually needs. Issue #77.")


def cmd_rows(a):
    """The full rows a run will edit — `todo` by default, 17 of 474 here."""
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    n = 0
    for r, d in zip(rows, parsed(cols, rows, a.file)):
        if a.status and status_of(d) != a.status:
            continue
        print(r)
        n += 1
    note(f"{n} row(s) with status {a.status!r} of {len(rows)}.")


FU_RE = re.compile(r"\bFU:(\d{4})-(\d{2})-(\d{2})\b")
APPLIED_RE = re.compile(r"^applied\s+(\d{4})-(\d{2})-(\d{2})\b", re.I)


def due_entry(row_text, status, today, within, stale_after):
    """Which of the TWO rules — if either — makes this row come out, NAMED.

    **«Due» without its rule is two findings printed the same way** (#934,
    owner's decision of 2026-09-30, *N = 10 jours par défaut, réglable*): a
    day an employer promised and a default delay are not the same claim, and
    a user reading «due» cannot tell which one he is being shown.

    **A promised date WINS, and the row is then never also stale.** An
    employer who named a day outranks our delay, and emitting the row under
    both rules would make one application look like two.

    **The floor is POSITIVE: only `applied` qualifies.** Listing the four
    states that must never come out — `rejected`, `no-go`, `discarded`,
    `todo` — would be a list of refusals, and a list of refusals bets that
    we enumerated the problem. A fifth state added upstream is excluded here
    by construction rather than by having been remembered.

    **The two rules answer with DIFFERENT fields on purpose.**
    `days_to_date` counts DOWN to a promised day and can be negative;
    `days_since_applied` counts UP from a send and never is. One field would
    be two grandeurs under one name, which is how a number gets read as the
    other one.
    """
    import datetime as dt
    m = FU_RE.search(row_text)
    if m:
        when = dt.date(*map(int, m.groups()))
        if (when - today).days > within:
            return None
        return {"rule": "promised", "follow_up": when.isoformat(),
                "days_to_date": (when - today).days,
                "state": "overdue" if when < today else "due"}
    cell = (status or "").strip()
    am = APPLIED_RE.search(cell)
    if not am:
        return None
    since = dt.date(*map(int, am.groups()))
    age = (today - since).days
    if age < stale_after:
        return None
    return {"rule": "default", "applied": since.isoformat(),
            "days_since_applied": age, "state": "stale"}


def configured_stale_after():
    """`(days, where)` for `thresholds.stale_after` — the DELAY's own meaning.

    **Issue #934 point 2.** The flag alone gave the setting somewhere to
    land; nothing read it, and #198 is this repository's precedent for the
    cost — a key that sat in a `config.yml` *"with a comment declaring it
    inert — no flag, no reader"*. A setting written that nothing reads has
    exactly the shape of a setting that works: the user types 25, the report
    keeps answering on 10, and no output disagrees with any other.

    **The config is opened by `_override.threshold`, never here.** The guard
    `test_only_this_one_adapter_reads_the_config` names four files and
    refuses a fifth; building the path in this module would have widened that
    door by one exception citing the four before it. Only what a DELAY means
    lives here — that it is a whole number, and that it is at least a day.

    **An ABSENT key is the ordinary case and returns `(None, where)`**, not a
    refusal: the default travels with the plugin, and a user who never opened
    that question is not misconfigured. A typo is no reason to refuse a
    report either — it falls back, and says which value it refused and why.
    """
    try:
        from _override import threshold
    except Exception as exc:                      # the repli SAYS its type
        return None, f"config door unavailable ({type(exc).__name__})"
    raw, where = threshold("stale_after")
    if raw is None:
        return None, where
    try:
        n = int(raw)
    except ValueError:
        return None, f"{where} is not a whole number of days"
    if n < 1:
        return None, (f"{where} is under one day, which would make every "
                      f"sent application due the moment it is recorded")
    return n, where


def resolve_stale_after(given):
    """The delay AND where it came from — three provenances, never merged.

    `argparse` carries `default=None` for exactly this: with `default=10`,
    *not given* and *given as 10* are the same value, so a user who types
    `--stale-after 10` would be told he is on the default. That is the
    smallest version of «two provenances for one grandeur, no label».
    """
    if given is not None:
        return given, f"--stale-after {given} on the command line"
    n, where = configured_stale_after()
    if n is not None:
        return n, where
    return 10, f"the plugin default of 10 day(s) — {where}"


def carries_a_date(row_text, status):
    """Whether this row could EVER come out — the denominator of the zero.

    A run that finds nothing has two readings and they are not the same
    finding: *nothing is due*, or *nothing could be*. Without this, both
    print one sentence.
    """
    return bool(FU_RE.search(row_text)
                or APPLIED_RE.search((status or "").strip()))


def cmd_due(a):
    """Rows carrying a follow-up date that has arrived.

    **The one thing a chat transcript cannot keep.** An interview ends with
    *"we will reply by the end of next week"* and a promise to present the file
    internally; a week later the date has passed and nothing knows. `FU:` is
    that date on the row, and this is the reading of it. Issue #69.
    """
    import datetime as dt
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    stale, stale_where = resolve_stale_after(a.stale_after)
    by_rule = {"promised": 0, "default": 0}
    dated = 0
    for r, d in zip(rows, parsed(cols, rows, a.file)):
        status = d.get("Status") or ""
        if carries_a_date(r, status):
            dated += 1
        e = due_entry(r, status, today, a.within, stale)
        if not e:
            continue
        by_rule[e["rule"]] += 1
        print(json.dumps(dict({
            "id": d.get("ID", ""), "company": d.get("Company", ""),
            "role": d.get("Role", ""), "status": status_of(d),
        }, **e), ensure_ascii=False))
    n = by_rule["promised"] + by_rule["default"]
    if n == 0 and dated == 0:
        note(f"NO ROW CARRIES A DATE — {len(rows)} row(s) read, none with a "
             f"`FU:` marker and none with an `applied <date>` status. **This "
             f"is not «nothing is due»: nothing COULD be.** The two readings "
             f"used to print the same sentence.")
    elif n == 0:
        note(f"nothing is due — {dated} of {len(rows)} row(s) carry a date, "
             f"and none falls within {a.within} day(s) of {today} or has "
             f"been waiting {stale} day(s) ({stale_where}). **That is an "
             f"answer, not a clean run.**")
    else:
        note(f"{n} row(s) to follow up: {by_rule['promised']} on a date the "
             f"employer promised (within {a.within} day(s) of {today}), "
             f"{by_rule['default']} on the {stale}-day delay "
             f"({stale_where}). Each line names WHICH rule brought it "
             f"out, and the delay names where it came from.")


def fingerprint(path):
    """`<mtime_ns>:<size>` — enough to notice somebody else wrote."""
    st = os.stat(path)
    return f"{st.st_mtime_ns}:{st.st_size}"


def cmd_stamp(a):
    """Take a fingerprint before reading; check it before writing.

    **`read it first, write it last, and never lose a row` is correct for one
    session and is the row-loss mechanism when two run.** The second writer's
    copy was read before the first writer's save, so its write drops every row
    the first one added — no error, no warning, and the file stays
    syntactically perfect. Issue #56.

    This is not hypothetical on this machine: three live sessions were counted
    on 2026-09-01 against one `$JOB_HUNT_HOME`, and the ledger was rewritten
    about fifteen times in one of them.

    **Detect, do not prevent.** No lock file, no daemon, nothing to clean up —
    a lock nobody releases is worse than the problem. A changed fingerprint
    means *re-read, re-apply, and say it happened*, which turns a silent loss
    into a visible retry.

        S=$(ledger.py stamp)          # before reading
        …                             # do the work
        ledger.py stamp --expect "$S" # before writing; exit 5 if it moved
    """
    if not os.path.exists(a.file):
        die(f"{a.file}: no such file", 2)
    now = fingerprint(a.file)
    if not a.expect:
        print(now)
        return
    if now == a.expect:
        note(f"unchanged since it was read ({now}).")
        return
    die(f"**{a.file} changed under you.** It was {a.expect} when you read it "
        f"and it is {now} now — another session has written to it since. "
        f"**Do not write your copy**: it does not contain their rows, and "
        f"writing it would drop them silently. Re-read the file, re-apply "
        f"your changes, and tell the user this happened.", 5)


def cmd_count(a):
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    heads = [(m.start(), m.group(0).strip())
             for m in re.finditer(r"^#{1,3} .*$", text, re.M)] + [(len(text), "")]
    sections = {t: len(text[s:e].encode())
                for (s, t), (e, _) in zip(heads, heads[1:])}
    print(json.dumps({"file": a.file, "bytes": len(text.encode()),
                      "ad_rows": len(rows), "columns": cols,
                      "sections": sections}, ensure_ascii=False))


def cmd_verify(a):
    """The invariant, as a check rather than as a sentence.

    `shared/pipeline-format.md` opens with *read it first, write it last, and
    never lose a row*. This is that, after the write.
    """
    text = read(a.file)
    cols, rows = ads_table(text, a.file)
    if len(rows) < a.before:
        die(f"{a.file} now has {len(rows)} ad row(s) and had {a.before} before "
            f"the write. **{a.before - len(rows)} row(s) were lost.** Restore "
            f"the file from the copy taken before the run and do not write "
            f"again until the merge is fixed.", 5)
    ragged = ragged_rows(cols, rows)
    if ragged:
        # **A row with shifted columns is a lost row that still counts.** The
        # count above cannot see it, and `index` only warned — an ad with a
        # wrong status is proposed again or buried. Issue #200: the pipe came
        # from an e-mail subject pasted into `Note`, unescaped.
        where = "; ".join(f"row {i} ({ident}): {n} cells"
                          for i, ident, n in ragged[:10])
        die(f"{a.file}: {len(ragged)} row(s) do not have {len(cols)} cells "
            f"and their status cannot be trusted — {where}. **A `|` or a "
            f"line break in a cell must be escaped at the write**: pass every "
            f"imported text through `ledger.py escape`, or compose the row "
            f"with `ledger.py row`. Fix the row(s) before relying on the "
            f"file.", 6)
    note(f"{len(rows)} row(s), was {a.before} — nothing lost "
         f"({len(rows) - a.before} added); every row has {len(cols)} cells.")


def cmd_escape(a):
    """`ledger.py escape "Antaes | Meeting confirmation"` → the same text with
    the pipe escaped. `-` reads stdin, for text too long or too quoted for an
    argument."""
    text = sys.stdin.read() if a.text == "-" else a.text
    print(escape(text))


def cmd_row(a):
    """`ledger.py row '{"ID": "linkedin:1", "Role": "…", …}'` → one row in the
    ledger's own column order, every cell escaped. The header is read from
    the file so a ledger that gained a column (`Pay`, 2026-08) is served in
    its own shape; `-` reads the JSON from stdin."""
    raw = sys.stdin.read() if a.json_text == "-" else a.json_text
    try:
        values = json.loads(raw)
    except json.JSONDecodeError as e:
        die(f"row: not a JSON object — {e}")
    if not isinstance(values, dict):
        die("row: expected a JSON object of {column: text}")
    text = read(a.file)
    cols, _rows = ads_table(text, a.file)
    unknown = sorted(set(values) - set(cols))
    if unknown:
        die(f"row: column(s) {unknown} are not in the ledger's header "
            f"{cols}")
    print(row(values, cols))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, h in (("index", cmd_index, "id, status and match only"),
                        ("rows", cmd_rows, "whole rows, by status"),
                        ("count", cmd_count, "rows and section sizes"),
                        ("due", cmd_due, "follow-up dates that have arrived"),
                        ("stamp", cmd_stamp,
                         "fingerprint before reading, check before writing"),
                        ("verify", cmd_verify,
                         "refuse a write that lost a row or shifted one"),
                        ("escape", cmd_escape,
                         "imported text, made safe for one cell"),
                        ("row", cmd_row,
                         "a whole row from JSON, every cell escaped"),
                        ("prior", cmd_prior,
                         "advice for a duplicate of a post already applied to")):
        c = sub.add_parser(name, help=h)
        if name != "escape":
            c.add_argument("--file", default=DEFAULT)
        if name == "escape":
            c.add_argument("text", help="the text, or - for stdin")
        if name == "row":
            c.add_argument("json_text", metavar="json",
                           help="{column: text}, or - for stdin")
        if name == "index":
            c.add_argument("--excluded-only", action="store_true",
                           dest="excluded_only",
                           help="only the statuses that exclude an ad")
        if name == "rows":
            c.add_argument("--status", default="todo")
        if name == "prior":
            c.add_argument("--ids", required=True,
                           help="every ledger id of the post, comma-separated")
            c.add_argument("--recipient", required=True,
                           help="the new ad's Company: who would receive this application")
        if name == "due":
            # **#934: N = 10 by the owner's decision of 2026-09-30.** It is a
            # flag so that the workspace setting has somewhere to land, and
            # the default travels with the plugin rather than with a run.
            c.add_argument("--stale-after", type=int, default=None,
                           help="days an `applied` row may wait with no "
                                "answer before it is to follow up. "
                                "Unset: `thresholds.stale_after` from "
                                "the workspace config, else 10")
            c.add_argument("--within", type=int, default=3,
                           help="days ahead to include (default 3)")
            c.add_argument("--today", help="YYYY-MM-DD, for testing")
        if name == "stamp":
            c.add_argument("--expect",
                           help="the fingerprint taken before reading. Exits 5 "
                                "if the file moved since")
        if name == "verify":
            c.add_argument("--before", type=int, required=True)
        c.set_defaults(func=fn)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
