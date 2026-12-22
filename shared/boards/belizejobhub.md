# Board adapter — Belize Job Hub (`belizejobhub.com`, Belize): a national job board — **«147 Jobs Found» on 2026-12-22, 147 of 147 emitted, from 35 employers**; adapter `belizejobhub.py` (#2689)

<!-- verified: 2026-12-22 -->

<!-- hosts: belizejobhub.com -->
<!-- script: belizejobhub.py -->
<!-- countries: BZ -->
<!-- terms-read: no-clause · https://belizejobhub.com/cms/terms-of-use · 2026-12-22 -->
<!-- content: measured · **`belizejobhub.py list`, 2026-12-22 09:03:49–09:04:05Z, exit 0, under Claude-User — «Showing Jobs : 1 - 24 Total 147», 7 pages, 147 distinct, 147 emitted, 0 unreadable.** Dates shown on the cards from 2026-09-23 to 2026-12-21; 35 employers, the largest 26, 20 and 16 jobs; every card says «Posted by employer». Job type shown on 32, blank on 115 · 2026-12-22 -->
<!-- witness: the list's own «Total 147», against the distinct job ids read · 2026-12-22 -->
<!-- route: http · 147 · 2026-12-22 -->

**What it is:** a job board for Belize, with an employer portal and an Android app. Employers post directly («Posted
by employer · Apply in Belize Job Hub»): hotels and resorts on the cayes, call centres, distributors in Belize City.
Found on 2026-12-22 by a web search during the coverage pass on the countries with one adapter; the country search of
2026-12-07 (#1366) had not met it. Issue #2689.

**Why it matters for a user:** Belize's other cards are government portals (one off, one measured empty), the
Chamber of Commerce's table and a ministry page that answers 404. This is the one board where private employers in
Belize post in volume.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:02:19Z): HTTP 200, 144 B, md5 `6b706d70b8c8`. `*` allows `/` and refuses
  `/admin/`, `/company-home`, `/home` and `/api/`; sitemap declared. `allowed()` opens `/` and `/search-jobs`,
  `certain: True`. No `Crawl-delay` (`crawl_delay: None`); the adapter waits 2 s between requests. The request goes
  out under **Claude-User**.
- **Terms** (`/cms/terms-of-use`, linked as «Terms Of Use» from `/`, 2026-12-22 09:02:36Z, 200, 40 106 B): the body is
  lorem ipsum, the template's placeholder: **placeholder text, no terms (2026-12-22)**. Do not read it as
  real terms. It is filed `no-clause`, not `none-found`, because the site does link a terms page and it was read
  (`shared/reading-terms.md`: `none-found` is a site that links none). This is the class Alerte Job's lorem ipsum got.

## The route

`/search-jobs` (2026-12-22 09:02:49Z, 200, 193 687 B) is rendered by the server: «147 Jobs Found», «Showing Jobs : 1 -
24 Total 147», 24 cards, and links to `/search-jobs?page=2` … `?page=7`. The adapter reads the lowest-numbered page
linked and not yet read, so no path is composed, and counts the distinct jobs against the stated total (exit 6 when
short). Only the list and its `?page=<n>` pages are requested: a job page, another query string, `/api/` (refused by
the rules) or another host is never sent.

**The record:** from each card, the job page (`/job/<slug>-<id>`) and its id, the title, the employer, the job type,
the listing's origin, the place, the date shown on the card and the salary text. The card has no closing date, so
none is invented; nothing is dropped as expired.
