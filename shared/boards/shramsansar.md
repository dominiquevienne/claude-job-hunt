# Board adapter — Shram Sansar (`shramsansar.gov.np`, Nepal): the public employment portal of the Ministry of Labour, Employment and Social Security — `shramsansar.py list [--foreign]`, **the domestic ads, or the foreign-employment ads the ministry requires to be published there, from the lists its own home page calls; the Nepali deadline kept in Bikram Sambat**

<!-- verified: 2026-12-09 -->

<!-- hosts: shramsansar.gov.np, api.shramsansar.gov.np -->
<!-- script: shramsansar.py -->
<!-- countries: NP -->
<!-- terms-read: no-clause · https://shramsansar.gov.np/terms-condition · 2026-12-11 -->
<!-- route: http -->
<!-- content: measured · **`shramsansar.py list` on 2026-12-09 08:11:45–08:11:57 UTC: 6 pages, 60 distinct domestic ads against «totalElements 60» — the whole list; title, location, job type, position type and BS deadline on 60 of 60, employer on 59, a salary range on 41 (19 «0 / 0» or absent, emitted null); 40 posted through an agency. `--foreign` at 08:11:14–08:11:35 UTC: 10 pages, 100 distinct foreign-employment ads against «totalElements 7558»; every field filled; work countries UAE 58, Kuwait 17, Qatar 11, Saudi Arabia 5, Cyprus 4** — the foreign list a declared sample · 2026-12-09 -->
<!-- witness: the portal's `totalElements` printed beside the pages read — never this run's denominator · 2026-12-09 -->

**Nepal's fourth adapter, and its public service, for the country's level 3. Measured
2026-12-09 08:08–08:12 UTC; issue #1893.** The host is the ministry's portal launched in 2025
(press reports of the launch: Swisscontact, Ekantipur, Ratopati); the API address is read from
the site's own client bundle. Nothing was composed.

**The rules.** `shramsansar.gov.np/robots.txt` answers 200 with the app's own HTML (841 B, the
md5 of `/`) — no rule; `api.shramsansar.gov.np/robots.txt` answers **401** («Full
authentication is required»). Both are an absence of rules (#201/#283): `allowed()` True, not
certain.

**The address**, in `/assets/index-Dm-JuKr8.js`: `BASE_API:"https://api.shramsansar.gov.np"`;
the home page calls `/public/jobs?page=0&size=6` and `/foreign-jobs/list?page=0&size=6` for
every visitor, and navigates to `/jobs/job-detail/<jobId>` and
`/foreign-jobs/job-detail/<id>`. Both lists answered 200 without a token.

**The calendar.** A domestic ad's `deadline` is a **Bikram Sambat** date («2083-09-01» on
2026-12-09). The adapter emits it as `deadline_bs`, never converted and never under a
Gregorian name. A foreign ad's `deadLineDate` is Gregorian at the source («2026-12-16») and is
emitted as `deadline`.

**The record — an allow-list.** Domestic: id, url, title, employer (both scrubbed of telephones
and e-mail addresses), location (in Nepali, as written), job type, position type, salary range
in NPR (null when the portal writes 0 / 0), `via_agency`, the relative age as written,
`deadline_bs`; an ad marked `expired` is counted, not emitted. Foreign: id, url, skill as
title, employer, `work_country`, salary and currency, `deadline`, `approved_demand` (men +
women approved by the Department of Foreign Employment). The `countries:` above is the
recruiting jurisdiction; the place of work of a foreign ad is its `work_country`.

**Exit codes:** 2 — page 0 failed or carried no `data.content`, after one re-read; 6 — a later
page failed, or an ad could not be read (the rest is printed).

## What the terms of use say

Read on 2026-12-11, at the address in this card's header, in a tab: the whole text, in Nepali.

It is a list of undertakings by jobseekers, employers, agencies and trainers about what they publish. Employers and
agencies promise not to pass a jobseeker's information on without written consent. Nothing on copying or on robots.
