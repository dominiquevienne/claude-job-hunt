# Board adapter — GovernmentJobs (`www.governmentjobs.com`, United States): NEOGOV's board of state and local government jobs — **closed to every robot in writing; `governmentjobs.py` requests nothing without the user's own key, and has never been run by this project**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.governmentjobs.com -->
<!-- script: governmentjobs.py -->
<!-- countries: US -->
<!-- content: indeterminate · **robots.txt read with certainty on 2026-12-09 at 23:31 UTC and again on 2026-12-10: `User-agent: *` / `Disallow: /`, the whole host closed (`host-closed`). No page was requested and no tab was opened. NEOGOV's own press release (early 2025) says about 50 000 openings: reported, not measured** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->
<!-- route: http -->

**What it is:** the public job board of NEOGOV, the software company many US states, counties and
cities recruit through. NEOGOV calls it the largest state and local job board in the country.

**The rule binds every route, a browser tab included.** The only way in is the key below, set by the
user. The owner confirmed on 2026-12-10 that the user may cross the refusal, after a disclaimer
(#2086, `shared/setup.md` 5h).

```yaml
boards:
  governmentjobs:
    enabled: true
    override_robots: true    # the user's line, in the user's name — absent or false → skipped, with the reason
```

**Without the key** the script sends nothing to the board, exits 7, quotes the rule and names the key.
**With it**, each run says what it crosses and whose address may be blocked.

```
governmentjobs.py search --keyword "librarian"     # 2 search pages, about 40 adverts, 5 s between requests
```

## Never run against the site: what rests on others

No page of this host was requested to write the adapter. Its shape comes from two public programs, read on
2026-12-10:

| What | Source | State |
| :-- | :-- | :-- |
| `/jobs?keyword=…&page=N`, 20 server-rendered cards, the link `a.job-details-link` | `JPetsis/jobscout` | «verified live 2026-10-15», in its words |
| An empty keyword gives a small featured list | the same | reported; so `--keyword` is required |
| Each advert page carries a schema.org `JobPosting`, with `datePosted` and `validThrough` | `kbwhodat/jobdrop` | reported, no date |

**The first real run is the first check.** If the search page has no such link, or the first three adverts
have no `JobPosting`, the run stops and says so. It never reports «no job» in that case.

**Not established:** the number of jobs for a keyword, the order of the list, the fields an agency leaves
empty, and whether the site answers our client at all.

**One refusal ends the run:** any HTTP code but 200, 404 or 410, and any anti-bot challenge. No retry, no tab.

**The record:** title, employer, place, state, contract, salary, dates. The text is counted, never copied.
E-mails and telephones are withheld from the emitted fields; a person's name in a title would pass.

**Never:** an applicant account, an application.
