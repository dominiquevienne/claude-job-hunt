# Board adapter — willhaben Jobs (`www.willhaben.at/jobs`, Austria): shipped as `willhaben_jobs.py` — **a DECLARED SAMPLE, pages 1 only, because `Disallow: /jobs/suche?*` closes the pager: `/jobs/suche` and the 40 query-free facets the pages write, 743 distinct of `totalResults` 14 184**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.willhaben.at -->
<!-- script: willhaben_jobs.py -->
<!-- countries: AT -->
<!-- terms-read: forbids-automation · https://www.willhaben.at/robots.txt · 2026-12-10 -->
<!-- content: measured · **`willhaben_jobs.py list`, 2026-12-09 20:03:53–20:05:16Z, exit 0: 41 pages 1 read (`/jobs/suche` and 40 facets of 40 written), 0 unread, 0 set aside; 743 distinct, 584 repeated across facets, 0 expired; sample 743 of `totalResults` 14 184.** Earlier (ab, #2004): **`/jobs/suche` (200, 484 197 B, 16:32:15 UTC, Claude-User, no challenge) carries a server-rendered `__NEXT_DATA__`: `totalResults` 14266, `adsPerPage` 30, 34 `entries`; `/jobs/suche?page=2&rows=30` REFUSED by `Disallow: /jobs/suche?*` under `*` (both tokens) — never fetched; pages 1 only: `/jobs/suche` and the 40 query-free paths the page links** · 2026-12-09 -->
<!-- witness: the board's own «14.266 Jobs» and `totalResults` 14266 · 2026-12-09 -->
<!-- terms: forbids-automation · comment in robots.txt · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in a comment of its `robots.txt`:

> «It is expressively forbidden to use spiders, search robots or other automatic methods to access willhaben.at. Only if willhaben.at has given such access is allowed.»

<https://www.willhaben.at/robots.txt>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.willhaben-jobs.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `willhaben_jobs.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**What it is:** the jobs vertical of willhaben, Austria's classifieds site, listed on the government's
page of general job boards (`oesterreich.gv.at`).

**Transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** `/` returned 200, 253 052 B, at
16:31:19Z. `/jobs/` returned 200, 325 322 B, at 16:32:09Z, «Die Jobplattform für Österreich mit
14.266 Jobs». `/jobs/suche` returned 200, 484 197 B, at 16:32:15Z. None had a challenge.
`props.pageProps.jobsSearchResultRoot.data` = `{adsPerPage: 30, totalResults: 14266, currentPage: 1,
selectedSorting: "publish_date_desc"}` with 34 `entries` (`id`, `title`, `slugTitle`, `company`,
`jobLocations`, `firstPublishDate`, `isExpired`, `employmentModes`, `salary`, `description`). The
advert URL is `/jobs/job/<slugTitle>/<id>`.

**Rules: the pager is refused in writing.** The guard was taken on the exact URL before the validated
read: `/jobs/suche?page=2&rows=30` and `/jobs/suche?page=2` → **`Disallow: /jobs/suche?*`**, group `*`,
ClaudeBot and Claude-User alike. **Never fetched.** A written Disallow binds every route, a tab
included. Its intent, as the pilot read it, is to keep the combinations of search uncrawled, not the
list. `/jobs/suche` without a query and the query-free paths the page links are allowed.

**The declared sample (validated by the pilot):** `/jobs/suche` plus the **40 query-free paths
`/jobs/suche/<slug>` written on `/jobs/` and `/jobs/suche`**: categories, regions, employment types,
and `firmen`, which an adapter checks before counting it. Each is read once, **never a `?`**. Each is
a page 1 of up to 30, deduped by id. **Sample N of 14 266, pages 1 only, `Disallow: /jobs/suche?*`.**

**Never emitted:** `description`. It carries recruiters' names and phone numbers (seen on entry 1),
and so do any contact fields (#75). `isExpired: true` is skipped.

## Shipped 2026-12-09 — `willhaben_jobs.py` (#2004)

**A declared sample, as the pilot validated.** The pager is refused in writing (`Disallow:
/jobs/suche?*`, both tokens), and **`gate()` refuses any `?` on `/jobs/suche` before asking the
rules**. The adapter reads, once each, page 1 of `/jobs/suche` and of every query-free
`/jobs/suche/<facet>` that `/jobs/` and `/jobs/suche` write. The facets are taken from the pages, never
from a list kept here: 40 on 2026-12-09, written relative on `/jobs/` and absolute on `/jobs/suche`.
`/jobs/suche/firmen` turned out to be a job list too. A facet without one would be named and set
aside.

**What the sample is:** 41 pages of 30 or more, newest first, gave 743 distinct adverts. 584 were
repeats across facets, deduplicated by `id`. That is 743 of `totalResults` 14 184, and the run line
says «sample N of `totalResults`, pages 1 only».

**The record** comes from `__NEXT_DATA__` → `jobsSearchResultRoot.data.entries`: id, title, employer,
places, position, employment modes, salary and its period, top job, and first publication. The advert URL
`/jobs/job/<slugTitle>/<id>` is the form the page writes for the entries it renders server-side.
**`description` is never emitted**: it carries recruiters' names and phone numbers. No contact field
is emitted either. `isExpired: true` is counted and not emitted. The test stands a synthetic description in for the
real one, so no personal data enters the repository.
