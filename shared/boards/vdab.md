# Board adapter — VDAB (`www.vdab.be`, Belgium): Flanders' public employment service — `vdab.py list`, **the newest ads through the vacancies sitemap its rules declare, never through the search API they refuse**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.vdab.be -->
<!-- script: vdab.py -->
<!-- countries: BE -->
<!-- terms-read: no-clause · https://www.vdab.be/disclaimer · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`vdab.py list` (defaults `--files 1 --ads 20`) on 2026-12-09 06:15:09–06:15:51 UTC: 1 of 217 sitemap files read, 2 000 ad URLs in it, the newest 20 asked, 20 read, 0 gone, title, employer, locality, postcode, employment types, posted and listed all filled** — a declared sample; VDAB's own FAQ states «more than 200,000 vacancies», a figure this run does not measure · 2026-12-09 -->
<!-- witness: the URLs counted in the files read, against the ads read, gone (404/410) and unreadable — printed by every run · 2026-12-09 -->

**Belgium's first public-service adapter, for the country's level 3 (the pilot's order).
Measured 2026-12-09 06:13–06:15 UTC; issue #1873.** The address comes from search results
that point at `www.vdab.be/jobs/vacatures` and `www.vdab.be/vindeenjob/vacatures/<id>/…`;
nothing was composed. The three other regional services — Le Forem (Wallonia), Actiris
(Brussels), ADG (German-speaking Community) — are not measured here.

**The rules** (`/robots.txt`, read and certain, 06:13:17 UTC) refuse among others
`/api/vindeenjob/` — the job search's data API — `/vacatures/`, `/zoeken/`, `/search/` and
`/*action=*`, and **declare** six sitemaps, among them
`/sitemap/vindeenjob/vacatures/index.xml`. The intent is plain: the search API is withheld,
the ads are offered through their sitemap. The adapter never asks the API for anything, and a
test asserts it.

**The sitemap.** The index lists 217 files `index-<year>-<week>-<n>.xml`, each with a
`lastmod`: 22 of 2024, 52 of 2025, 143 of 2026, ten of week 50 dated 2026-12-09. A file holds
up to 2 000 `<url>` entries `/vindeenjob/vacatures/<id>/<slug>` with their own `lastmod`. A
2024 file (176 URLs) still pointed at a live ad posted in **2014**: the files read as the live
inventory sorted by last change, not as a log of postings. Whether a closed ad leaves the
sitemap is not measured; an ad that answers 404 or 410 is counted `gone` and never emitted.

**The ad page** is server-rendered with one schema.org `JobPosting`: `title`,
`hiringOrganization.name`, `jobLocation[].address` (locality, postcode, country),
`employmentType[]`, `datePosted`; no `validThrough`. `datePosted` can be old (2023 for an ad
re-listed on 2026-12-07): `posted` and `listed` are two different dates and both are given.

**The record:** id, url, title and employer (scrubbed of telephones and e-mail addresses),
locality, postcode, country, employment types, `posted` (the day of `datePosted`), `listed`
(the day of the sitemap `lastmod`). **Never the description.**

**Exit codes:** 2 — the index failed, or listed no vacancy file after one re-read; 6 — a
sitemap file failed or an ad page carried no `JobPosting` (the rest is printed); 7/8 — the
rules refuse or could not be read for a URL about to be asked.

**Pace:** 2 s between requests (no `Crawl-delay` is written); the default run is 22 requests.
