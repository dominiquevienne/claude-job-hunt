# Board adapter — The Gambia's civil service (`pscgov.gm`, the Public Service Commission): shipped as `pscgambia.py`, the vacancies page read announcement by announcement — **26 announcements, 108 positions on 2026-12-08**; `gambia.gov.gm/vacancies/` only links to it

<!-- verified: 2026-12-07 -->

<!-- hosts: pscgov.gm, gambia.gov.gm -->
<!-- script: pscgambia.py -->
<!-- countries: GM -->
<!-- terms-read: none-found · https://pscgov.gm/ · 2026-12-10 -->
<!-- content: measured · **`pscgambia.py jobs` read 26 announcements of the 26 «VACANCY ANNOUNCEMENT» on `/vacancies-1/` (6 accordions; 108 positions), every one with grade, salary in dalasis and closing date, 2026-12-08 00:10:49Z; `gambia.gov.gm/vacancies/` carries no advert, only links to the PSC and to GamJobs.** Earlier: **`https://pscgov.gm/vacancies-1/` 200 ×2 (238 947 B, md5 a7de0105b8b2 identical), «Vacancies – PUBLIC SERVICE COMMISSION», with «Apply Online»; `https://gambia.gov.gm/vacancies/` 200 ×2 (185 243 B, md5 0939d9280608 / b5d20f72a3d7), «Vacancies – The Official Website of The Government of The Gambia» — the portal links both. Rules of both hosts open (188 B and 192 B), each declaring `wp-sitemap.xml`. No count stated** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**2026-12-10 (#2166) — a notice past its «no later than» is no longer emitted**, only counted; the
last day itself is still open. Live run 08:19:56Z: 26 notices, 1 past, 25 emitted.

**Found by the Gambia search of #1371 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:57–07:59 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1371; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('pscgov.gm', '/vacancies-1/')   open, certain
GET https://pscgov.gm/vacancies-1/              200 ×2
GET https://gambia.gov.gm/vacancies/            200 ×2
```

The Commission announces civil-service vacancies; whether the two pages carry
the same notices is the next measure.

## Shipped 2026-12-08 — `pscgambia.py` (#1553)

**Do the two pages carry the same notices?** No: `gambia.gov.gm/vacancies/` («Jobs in The Gambia») is 483 characters of text linking to the Public Service Commission's site and to GamJobs; **the notices are on `pscgov.gm/vacancies-1/` alone.**

**What a notice is.** The page groups notices in Elementor accordions, and an accordion can hold several: on 2026-12-08 the Ministry of Agriculture's held 21 of the 26. The unit read is the text «VACANCY ANNOUNCEMENT», each under the accordion it sits in, with «JOB TITLE», «Number of Vacancies», the grade and salary of the Government Integrated Pay Scale (`D101,892.00 … per annum`, carried as `salary_min`/`salary_max` in GMD a YEAR) and «no/not later than 31st December, 2026». **No total is stated**: the denominator is the notices on the page; one without a readable title makes the run PARTIAL (exit 6).

**Address and key.** Notices have no address of their own; `url` is the page, and the ledger key hashes the title with the department, so a reordering keeps it. The descriptions are not carried (the page's header has the Commission's telephone and e-mail); the department sentence is kept, scrubbed.

