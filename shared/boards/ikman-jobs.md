# Board adapter — ikman.lk Jobs (`ikman.lk`, Sri Lanka): the Jobs category of the country's largest classifieds site — `ikman_jobs.py list`, **the newest job ads from the page's own `initialData`; the posters' mobile numbers never emitted**

<!-- verified: 2026-12-09 -->

<!-- hosts: ikman.lk -->
<!-- script: ikman_jobs.py -->
<!-- countries: LK -->
<!-- terms-read: no-clause · https://ikman.lk/en/terms · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **`ikman_jobs.py list` (default `--pages 4`) on 2026-12-09 07:12:26–07:12:35 UTC: 4 pages, 103 distinct job ads against «total 10279»; title, category, location, age and application channels filled on 103 of 103, employer on 85 (18 «Private Poster»); channels: phone only 77, dashboard and phone 14, dashboard only 12; no telephone number in the output** — a declared sample; the stated total is printed, never the denominator · 2026-12-09 -->
<!-- witness: the site's `paginationData.total` printed beside the pages read — never this run's denominator · 2026-12-09 -->

**Sri Lanka's fourth adapter, for the country's level 3. Measured 2026-12-09 07:10–07:12 UTC;
issue #1885.** The address is the board's own; nothing was composed.

**The rules** (2 279 B, 07:10:54 UTC) name `ClaudeBot`, `anthropic-ai`, `Claude-SearchBot`
and other AI agents and allow them `/` — but **not `Claude-User`, the token this project
sends**, so the `*` group governs us. `*` refuses query parameters (`sort=`, `filters=`,
`query=`, `type=`, `phones=` …), account, edit and payment paths and `/*--*`.
`allowed("ikman.lk", "/en/ads/sri-lanka/jobs")` and `…?page=2` both answer **allowed,
certain, under `*`** («no `Disallow` matches this path in `*`», 2026-12-09); the named
groups decide nothing for us.

**The page.** `/en/ads/sri-lanka/jobs` (774 738 B) ships `window.initialData`;
`serp.ads.data` holds `ads` (25 a page plus a top ad) and `paginationData` {total 10 279,
pageSize 25}. An ad carries id, slug, title, `details` (the employer, or «Private Poster»),
category, location, `timeStamp` — a relative age as the site writes it («1 hour», «6 days»,
«bump_up») — and `isJobAd.apply_via`, **whose values are the poster's mobile numbers** on 24
of the first 26 ads.

**The record — an allow-list:** id, url (`/en/ad/<slug>`), title and employer (scrubbed of
telephones and e-mail addresses), category, location, `age` as written, `top_ad`, and
`apply_channels` — the channels' names (`phone`, `dashboard`, `email`, `external`), never their
values. **Never a telephone number, never the description.** There is no absolute date on a
list ad.

**Exit codes:** 2 — page 1 failed or carried no `initialData`, after one re-read; 6 — a later
page failed, or an ad could not be read (the rest is printed).
