# Board measurement — willhaben Jobs (`www.willhaben.at/jobs`, Austria): 14 266 jobs, `__NEXT_DATA__` server-rendered; `Disallow: /jobs/suche?*` closes the pager, so a declared SAMPLE of pages 1 only (#2004)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.willhaben.at -->
<!-- script: none -->
<!-- countries: AT -->
<!-- content: measured · **`/jobs/suche` (200, 484 197 B, 16:32:15 UTC, Claude-User, no challenge) carries a server-rendered `__NEXT_DATA__`: `totalResults` 14266, `adsPerPage` 30, 34 `entries`; `/jobs/suche?page=2&rows=30` REFUSED by `Disallow: /jobs/suche?*` under `*` (both tokens) — never fetched; pages 1 only: `/jobs/suche` and the 40 query-free paths the page links** · 2026-12-09 -->
<!-- witness: the board's own «14.266 Jobs» and `totalResults` 14266 · 2026-12-09 -->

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
