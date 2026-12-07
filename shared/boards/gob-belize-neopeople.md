# Board measurement — Government of Belize Job Opportunities (`gobjobs.neopeople.bz`, Belize): the State's own vacancies on the NeoPeople platform — **the former `jobs.publicservice.gov.bz` now redirects here, and the list is served** (five postings with «total openings»); the newer address `gob.neopeople.bz` refuses everyone in writing (`Disallow: /`); no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: gobjobs.neopeople.bz, jobs.publicservice.gov.bz -->
<!-- script: none -->
<!-- countries: BZ -->
<!-- content: measured · **`https://jobs.publicservice.gov.bz/` redirects to `https://gobjobs.neopeople.bz/`, 200 ×2 (16 642 B, md5 21bd99d3d087 identical), nginx, «Government of Belize Job Opportunities | NeoPeople», filters by department, work type and location; five postings (`apply.php?id=40…44`), each with its openings («2 openings», «2 total openings»). `gobjobs.neopeople.bz/robots.txt` 404 (absent, certain). The address a search engine gives for the new portal, `https://gob.neopeople.bz/jobs/`, is refused by its own rules to everyone — `User-agent: *` / `Disallow: /` — and was not fetched** · 2026-12-07 -->
<!-- witness: the openings each posting prints · 2026-12-07 -->
**Found by the Belize search of #1366 (a country never searched) — the country
page named no national host; two searches — measured 2026-12-07 07:34–07:35 UTC
by the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1366; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('gobjobs.neopeople.bz', '/')   open, certain (404: no rules file)
GET https://jobs.publicservice.gov.bz/         200 ×2 via gobjobs.neopeople.bz — five postings
_robots.allowed('gob.neopeople.bz', '/jobs/')  REFUSED — User-agent: * / Disallow: / (not fetched)
```

The State as employer, not the employment service: the civil-service list.
