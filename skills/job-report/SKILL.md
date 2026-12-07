---
name: job-report
description: List the job applications recorded in the pipeline ledger between two dates, and count what was actually sent. Defaults to the current month (1st → today). Use when the user asks "how many applications this month?", "list my applications between X and Y", "combien de candidatures ce mois-ci ?", "récap de mes candidatures", or wants the volume of applications sent over a period — including for an unemployment-office declaration.
user-invocable: true
allowed-tools: Bash(*), Read
---

# Applications report

Reads the ledger that `job-scan` and `cover-letter` maintain, and lists the
applications whose status date falls inside a period.

**Shared references:**

| File | When |
| :-- | :-- |
| `shared/never-fail-silently.md` | **Always.** A count is the one output where a silent omission is invisible |
| `shared/workspace.md` | Locating the ledger |
| `shared/pipeline-format.md` | What each status means |
| `shared/modules/*.md` | Only those enabled in `config.yml` |

## Run it

```bash
JOB_HUNT_HOME="$(python3 "${CLAUDE_PLUGIN_ROOT:-.}/bin/workspace-path.py")"
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-report/scripts/list_applications.py" [options]
```

*(`<this skill's folder>` used to stand where that path is — **a literal
placeholder, not a variable**, in the one skill that already used
`${CLAUDE_PLUGIN_ROOT}` twice elsewhere in this same file. Issue #112.)*

**Then, once, quietly:**

```bash
python3 "${CLAUDE_PLUGIN_ROOT:-.}/bin/version-check.py"
```

**It prints nothing when the workspace is current**, which is the normal case
— no version line, no reassurance. When a newer release exists it prints one
short block naming it and the host commands that fetch it. **Pass it on as it
is and carry on**: updating is the host's action, the plugin changes nothing,
and the user's task is not interrupted for a version number. Cached for a day;
every failure is silence. Issue #79.

With **no options**: applications **actually sent** — statuses `applied` *and*
`rejected` — from the **1st of the current month** to **today**. That is the
default the user almost always means; pass `--from`/`--to` only when they name
a different period.

| Option | Default | Meaning |
| :-- | :-- | :-- |
| `--from YYYY-MM-DD` | 1st of current month | inclusive start |
| `--to YYYY-MM-DD` | today | inclusive end |
| `--status` | `applied,rejected` | comma-separated kinds, or `all` (`applied`, `rejected`, `no-go`, `todo`, `discarded`) |
| `--format` | `table` | `table` (terminal), `md` (markdown), `json` |
| `--file` | `$JOB_HUNT_HOME/job-pipeline.md` | another ledger |
| `--events CSV` | *(off)* | the `evenements` tab as CSV: adds a **State** column and flags anything below `haute` confidence |

```bash
# this month (default)
python3 scripts/list_applications.py

# July 2026
python3 scripts/list_applications.py --from 2026-07-01 --to 2026-07-31

# everything with a date, as a markdown table
python3 scripts/list_applications.py --from 2026-01-01 --status all --format md
```

## Resolving the period from what the user said

Compute the dates yourself and pass them explicitly — the script does no
natural-language parsing:

- "this month" / nothing said → omit both flags.
- "last month" → 1st to last day of the previous month.
- "this week" → Monday → today.
- "since the 15th" → `--from` the 15th of the current month, no `--to`.
- A single date mentioned → treat it as `--from`.

Take today's date from the environment, never a guess. **Say which period you
used**, so a wrong interpretation is visible immediately rather than silently
producing a plausible number.

## What counts as an application

The ledger's `Status` column carries the date: `applied YYYY-MM-DD`,
`rejected YYYY-MM-DD`, `no-go YYYY-MM-DD`. Rows that are `todo` or `discarded`
have no date and are never counted.

**`rejected` counts as an application, and this is not negotiable.** It means
the application went out and the employer answered no. It is a real
application: it belongs in the volume the candidate reports, and it is exactly
the population that gets forgotten. Counting `applied` alone is a known,
documented way to under-report — see `shared/pipeline-format.md`. Hence the
default filter `applied,rejected`.

So the number is **applications actually sent**, not ads scanned. If the user
seems to want the scanned volume instead, say so and use `--status all`, or
read the ledger's `## Log` section.

## Legacy ledgers

The script also accepts the older French status vocabulary
(`postulé le <date>`, `refusé le <date>`) so a ledger that has not been migrated
still reports correctly. It reads column names **from the table header** rather
than by position, so a ledger with or without the `Pay` column both work.

If it finds French statuses, **say so** and offer to migrate the file — running
two vocabularies indefinitely is how one of them silently stops matching.

## Reporting back

Give the **count first**, then one line per application (date · company ·
role), plus the status when it is not a plain `applied`. Keep the note column
out unless it explains something — an application sent through an external ATS,
say. Report in the user's `languages.interface`; the script's own output is
English.

**Then the omissions, per `shared/never-fail-silently.md`.** The script reports
them in `meta`; pass them on rather than presenting a clean number:

- rows whose status could not be parsed,
- rows counted but with no reconstructible ad URL (an id of `—`, or a board
  with no URL template),
- the total row count the number was drawn from, as *n of m*.

If **zero** applications fall in the range, say so plainly **and give the date
of the most recent one outside it** — that is usually the real question behind
an empty result, and an unexplained zero is indistinguishable from a broken
filter.

### Applications that reached an interview

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-report/scripts/list_applications.py" --interviews
```

**Volume sent is an effort metric; interviews obtained is the outcome one** —
and it is the answer to a question the unemployment office asks and the
candidate asks themselves. A row carries `` `IV:YYYY-MM-DD` `` per meeting and
**keeps its status**, so an application that reached an interview never stops
counting as an application sent.

**Report both numbers with their denominators, never a conversion rate.**
Meetings *held* in the window can belong to applications sent months earlier,
and applications *sent* in the window have had less time the later they went
out. The script prints both and says so; pass that on rather than dividing one
by the other.

**And when nothing comes back, say which silence it is** — no row carries a
marker, or none falls in the window. A meeting nobody recorded looks exactly
like a meeting that did not happen.

### The state a mailbox scanner found — `--events`

**Off unless the user asks.** It takes the `evenements` tab of the events sheet
(issue #1307) exported as CSV, and adds a **State** column to the listing:
`sent` · `acknowledged` · `interview` · `refused` · `action required`.

```bash
python3 scripts/list_applications.py --from 2026-11-01 --events ~/Downloads/evenements.csv
```

**The column carries its PROVENANCE, and that is not decoration.** A state read
from the sheet is marked `from the sheet`; a row with no event keeps the state
the **ledger** states. Two provenances under one word would make a mailbox
event and our own record indistinguishable, and the repair for that is the
label, never picking one of the two.

**Nothing in this report edits the ledger.** When the two disagree — a refusal
on a row still `applied`, or any later move on a row already `rejected` — the
line is marked `DIVERGENCE` and the reason is printed. The edit itself belongs
to `/job-sync`, which proposes it and applies nothing without a yes.

**Read every `!` line under the table before reporting a state to the user.**
Four of them change what a state is worth:

- **below `haute` confidence** → marked `to confirm`. It is a proposal, not a
  fact: say so when you relay it.
- **an event naming no single application** → printed as **suggestions** with
  its `candidats_possibles`. It is attached to nothing, and guessing which
  application it belongs to is exactly what the producer refused to do.
- **an event for an id this ledger does not know** → named, one line per id.
  Someone believes an application was sent that we do not carry.
- **a value the contract does not declare** → carried as it came. An unknown
  event type shows as `? unknown event type: <value>` and is never folded into
  `sent`, which is what would make a producer's new event look like a row
  nothing has happened to.

**A CSV it cannot read is REFUSED, with its own exit code** — `4` when the file
is not there, `5` when it is readable and is not that tab — and never read as
«no events». If the command exits non-zero, say which of the two it was; do not
report a listing without states as if the sheet had been consulted.

*`--events` does not combine with `--interviews`: that report filters on the
meeting date and carries no state column. The command refuses the pair rather
than ignoring the flag.*

### Follow-ups — TWO rules, and each line says which one brought it out

**Run this whenever a report is produced**, and put the result at the top:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-scan/scripts/ledger.py" due --within 3
```

**This heading used to read «&nbsp;whose date has arrived&nbsp;», which
described half of what the command does** — a sentence true of half a command
ages without ever becoming false. There are two rules, they are not the same
claim, and every line names its own:

| `rule` | what it means | the fields it answers with |
| :-- | :-- | :-- |
| `promised` | **somebody named a day** in a conversation — *"we will reply by the end of next week"*, *"relance le 14.09"* | `follow_up`, `days_to_date` — counts DOWN, can be negative |
| `default` | the application was **sent and nothing came back** for long enough | `applied`, `days_since_applied` — counts UP, never negative |

A promised date **wins**: a row that carries one never also comes out as
stale, or one application would look like two. The `FU:` marker is the one
thing a chat transcript cannot keep; `shared/interview-debrief.md` is where it
gets written. Issues #69 and #934.

**Say it to a person, not as a threshold** (#934 point 3, the owner's own
example: *«&nbsp;Votre candidature pour le poste de X chez Y date de 12 jours.
Souhaitez-vous relancer&nbsp;?&nbsp;»*). Write it in the user's language, one
line per row, and let the rule choose the sentence:

- `default` → *"Your application for **&lt;role&gt;** at **&lt;company&gt;** was
  sent &lt;`days_since_applied`&gt; days ago and has had no answer. Would you
  like to follow up?"*
- `promised` → *"**&lt;company&gt;** said they would come back to you by
  &lt;`follow_up`&gt;"* — then *"which was &lt;n&gt; days ago"* when
  `days_to_date` is negative, or *"which is in &lt;n&gt; days"* when it is not.

**Never print the delay itself at the user** — not *"past the 10-day
threshold"*. It is a setting they may never have opened, and it explains
nothing about their application. It belongs in the report only when they ask
why a row came out, and then it comes with its provenance.

**When nothing comes back, say which silence it is**: no row COULD be due —
none carries a date at all — or none is due yet. `ledger.py` prints that
distinction itself, with the delay it used and where that value came from
(the command line, `thresholds.stale_after` in the workspace config, or the
plugin default). Pass it on rather than reporting a clean sheet.

### It does not offer to enable a board, and that is deliberate

`cover-letter` offers to switch on an unconfigured board when the user pastes a
URL from one (issue #80). **This skill does not, and should not be given the
ability.** The offer's rule is that it rides in a question already being asked
— and this skill asks none: it has no gate, and `AskUserQuestion` is not in its
`allowed-tools`. A report on a past period is also the wrong moment: the ad is
weeks old and the interest has cooled, where a pasted URL is interest proved a
minute ago.

## When an unemployment-declaration module is enabled

If `config.yml` sets `modules.unemployment_declaration`, read that module and
**always surface the undeclared applications**: the script counts rows carrying
a `JR:missing` marker and reports it as `jr_missing` in `meta`.

A period report is the moment the user is thinking about their declaration, so
naming the gap there is worth more than any total. List those rows explicitly —
company, role, date — and repeat the module's responsibility line: the
declaration is theirs to check and submit.

**`jr_missing` is half the picture, and the visible half.** A row already
declared whose employer has since answered no still reads *En suspens* in
job-room: it misses nothing, so it is counted nowhere, and only a comparison
between the status date and the `JR:` date finds it. A refusal dated the very
day of its declaration is one of these too. A refusal dated BEFORE its
declaration is listed apart (`declared_after_refusal`): job-room may or may
not hold the answer, and the plan says so instead of guessing. Every sent row
lands in exactly one list of the plan (#1394). When the user is heading for a
declaration session, hand them both lists:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-report/scripts/jobroom_sync.py" plan
```

The same script carries the **duplicate gate** that any writing into job-room
must pass — `check`, fed `get_page_text` and never `read_page`. See the
`job-room-ch` module for the rule and for why the distinction matters.
