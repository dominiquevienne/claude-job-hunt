---
name: job-stats
description: Response statistics for the job applications sent in a window of dates — acknowledgements, contacts, interviews, refusals, no news, and the delays to a first answer and to a refusal — each rate with its numerator and denominator. Defaults to the current month (1st → today). Reads the pipeline ledger and, when given, the `evenements` tab; makes no request and writes nothing. Use when the user asks "mes statistiques du 9 novembre au 22 décembre", "quel est mon taux de réponse ?", "who answered me this month?", "combien de refus ?", "how long do employers take to answer?".
user-invocable: true
allowed-tools: Bash(*), Read
---

# Response statistics

`/job-report` counts what was **sent**. This skill measures what **came back** for the
applications sent in a window. Issue #2804, tranche 1: the ledger and the `evenements`
tab only. The mailbox and the calendar are tranche 2 and are not read here.

**Shared references:**

| File | When |
| :-- | :-- |
| `shared/never-fail-silently.md` | **Always.** A rate is where a silent omission is invisible |
| `shared/workspace.md` | Locating the ledger |
| `shared/pipeline-format.md` | What each status and marker (`IV:`, `OK:`) means |

## Run it

```bash
JOB_HUNT_HOME="$(python3 "${CLAUDE_PLUGIN_ROOT:-.}/bin/workspace-path.py")"
python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-stats/scripts/job_stats.py" [options]
```

| Option | Default | Meaning |
| :-- | :-- | :-- |
| `--from YYYY-MM-DD` | 1st of current month | first send date of the cohort, inclusive |
| `--to YYYY-MM-DD` | today | last send date of the cohort, inclusive |
| `--events CSV` | *(off)* | the `evenements` tab as CSV (#1307), as for `/job-report --events` |
| `--recent-days N` | 14 | applications younger than this are shown apart |
| `--format` | `text` | `text` or `json` |
| `--file` | `$JOB_HUNT_HOME/job-pipeline.md` | another ledger |

Pass `--events` when `integrations.events_sheet.enabled` is `true` in `config.yml` and the
user has the tab as CSV. Ask for its path. Never fetch it.

**Every figure comes from the script. Compute no rate by hand**, and relay each one as the
script prints it: `num / den`, never a bare percentage.

## What it counts, and from where

| Measure | Ledger | Events file |
| :-- | :-- | :-- |
| Acknowledged | — | `accuse_reception` |
| Contacted | `` `OK:` `` marker | `demande_action` |
| Interview | `` `IV:` `` marker | `entretien` |
| Refused | — | `refus` |
| No news | no marker | and no event |
| Send → first answer, send → refusal | medians, each over its own `n` | |
| Answered at least once | by site (the id's prefix), by score band | |

**The cohort is the applications whose send date is in the window**: `applied` rows by their
status date, `rejected` rows by their `` `SENT:YYYY-MM-DD` `` marker (Q98), read first. Answers are counted
up to the report day. Prose in `Note` is never read as an answer: only the markers are.

## Read every `!` line before you report a rate

- **Refused rows that have lost their send date.** A `rejected` status keeps only the
  refusal's date (`shared/pipeline-format.md`); a row without `SENT:` (older than the rule,
  or with two different dates, or one after the refusal) is listed with the reason, never
  placed in the window, and never given a guessed date. Say which measures they limit, as
  printed: the cohort, the refusal rate, the send → refusal delay.
- **Backfill, only on a yes.** `--propose-sent` (with `--candidatures <the tab as CSV>` for
  the sheet's `date_envoi`) prints a proposed date and its source for each such row. Show
  the list to the user; **write `` `SENT:<date>` `` into a row's `Note` only for the rows
  they accept**, and nothing for a row with no proposal. The script writes nothing.
- **Recent applications** are shown apart and left out of the rates: they have not had time
  to be answered.
- **Unattributed events** name no single application. They are counted apart and attached
  to nothing.
- **Days with no event at all.** The mailbox agent may not have run. Say so **before**
  quoting any rate that the events file feeds.
- **Below `haute` confidence**: those events are proposals, not facts.

**Without `--events`**, acknowledgements and refusals are **not computable**, and the
report says so instead of printing 0. Interviews and contacts still come from the markers.

## Not computed in this tranche

The report names these every time:

- **A site's confirmation** («your application was sent to…» from LinkedIn, jobup,
  jobs.ch, Indeed) **is not the employer's acknowledgement**. The events tab has no sender
  column, so the two cannot be told apart here.
- **LinkedIn refusals** read like acknowledgements. Only their template
  (`email_jobs_application_rejected_01`) says otherwise, and the tab has no template column.
- **Agency or direct employer**: the ledger does not record it.

## What it never does

It makes no request and writes nothing: not the ledger, not the sheet. A refusal the events
know and the ledger does not is a matter for `/job-sync`, which proposes the edit and applies
nothing without a yes.

A CSV that is not the `evenements` tab is refused with the reader's own exit code: `4` not
there, `5` not that tab. It is never read as «no events».
