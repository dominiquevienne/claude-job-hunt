# Board measurement — Agrarjobbörse (`www.agrarjobboerse.de`, Germany): the farming job exchange — **its list answered «Keine Ergebnisse» twice while its home page links 3 live adverts**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.agrarjobboerse.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- content: indeterminate · **`/de-de/jobboerse/stellenangebote` (200, 07:23:41 UTC) and the home page's own filter (07:26:03 UTC) both say «Keine Ergebnisse gefunden», while `/` links 3 live adverts. The cause is not known** · 2026-12-10 -->
<!-- witness: none — no total and no list were read · 2026-12-10 -->

**What it is:** The farming job exchange run by the Chamber of Agriculture of Lower Saxony.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **A zero that the home page contradicts is not a measure**: one real tab would say whether a search must be filled in first.
- The advert read was in Switzerland, with a `JobPosting`.
- People looking for work have their own section: never read.

## The tab, after the HTTP read

The list page displays in a real tab and shows **no advert either** (08:12:09 UTC). A place or a word may have to be given first.
Not established, so no route.

**Ticket:** #2147 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
