# Board measurement — Persmind (`persmind.com`, Saudi Arabia): **its rules name `Claude-User` and close the whole host to it**

<!-- verified: 2026-12-10 -->

<!-- hosts: persmind.com -->
<!-- script: none -->
<!-- countries: SA -->
<!-- terms-read: unreadable · https://persmind.com/ · 2026-12-19 -->
<!-- content: indeterminate · **robots.txt read with certainty at 03:27:11 UTC: the `claude-user` group closes `/` (`host-closed`). No page was requested and no tab was opened** · 2026-12-10 -->
<!-- witness: none — no list was read; a search result quotes its own page on over 5 700 openings in July 2026, reported and not measured · 2026-12-10 -->

**What it is:** a job platform that came up in a search for Saudi boards. Nothing on the host was read.

**The rule binds every route, a browser tab included.** Only an `override_robots` set by the user would
reopen it.

**No adapter yet, and why (2026-12-10, #2094).** The owner confirmed that a user may cross a written refusal
with `boards.persmind.override_robots: true`. But an adapter needs to know the shape of the pages, and
nothing public and allowed gives it: the rules file declares no sitemap, and no public program was found that
reads this board. A search engine only shows addresses such as `/en/tag/saudi-arabia-jobs/`. No shape is
invented. **What would unblock it:** a user who sets the key and shares the form of one list page and one
advert, without personal data.

**Ticket:** #2094 (adapter).

**Never:** another name or a tab to get around the rule.

## The terms of use have not been read

Not read (2026-12-12, #2273), one attempt: its `robots.txt` closes the whole host to `Claude-User`, which binds every route, a tab included; the page that would link the terms was not opened. Not read is not forbidden.

## Terms of use

*Read 2026-12-19 for #2273.* **Not requested.** On 2026-12-19 at 09:32:34Z, `bin/fetch-body.py` refused before sending: its `robots.txt` closes everything to `User-agent: claude-user`, a refusal that names an agent we would arrive as. A `Disallow` we have read binds every route, the tab included, so no page of the host was opened and its terms could not be looked for. This card ships no script.
