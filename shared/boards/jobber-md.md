# Board adapter — Jobber («jobber.md», Moldova): the pages render page one only, the list is the API they call (`api.jobber.md/jobs/filters`) — **1342 jobs emitted, and the API states 1342**; the title's «3996 current vacancies» is another figure; adapter `jobber_md.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: jobber.md, www.jobber.md, api.jobber.md -->
<!-- script: jobber_md.py -->
<!-- countries: MD -->
<!-- terms-read: no-clause · https://jobber.md/terms-conditions/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1504): `/en/jobs/` carries one dehydrated react-query result (36 jobs, `total: 1342`, `totalPages: 38`), and `?page=N` and `/en/jobs/N/` both serve that same page one — the rest is fetched by the client from `https://api.jobber.md`, the `API_URL` of the site's own bundle, `GET /jobs/filters?page=N&limit=L`. `jobber_md.py list` asks it 200 a page: 7 requests, 1342 jobs, 1342 distinct ids, equal to the API's `total` 1342 (run 11:52 UTC). The rules of «jobber.md» name `Claude-User` in its own group with `Allow: /` (the `*` group's `Disallow: /api/*` is not addressed to us; `allowed()` open, certain); `api.jobber.md/robots.txt` is a 404 (no rules, certain). The title's «3996 current vacancies» is neither the API's `total` (1342) nor the job sitemap's 1412 ids: not used. Each job: title, employer, place, city, category, date, salary (`salaryMin: 1` on 86 of the first 200 is a placeholder). `contactEmail` and `contactPhoneNumber` are fields of the list itself (256 of 1342 records carried one): never emitted, declared in `withheld_fields`** · 2026-12-07 -->
<!-- witness: the API's own `total`, printed by `jobber_md.py` beside the distinct ids — «1 342 emitted, the board states 1 342 — equal» on 2026-12-07 11:52 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1504.** Measured 11:49–11:53 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://jobber.md/robots.txt          200, 948 B — Claude-User: Allow: / ; * : Disallow: /api/* …
GET https://jobber.md/job/sitemap.xml     200 — 1412 <url>, 1412 distinct ids, three languages each
GET https://jobber.md/en/jobs/            200 — RSC: 36 jobs, total 1342, totalPages 38
GET https://jobber.md/en/jobs/?page=2     200 — the same page one;  /en/jobs/2/ the same
GET https://api.jobber.md/robots.txt      404 — no rules, certain
GET https://api.jobber.md/jobs/filters?page=2&limit=36    200 — page 2, ids not page one's
GET https://api.jobber.md/jobs/filters?page=1&limit=200   200 — 200 jobs, totalPages 7
GET https://jobber.md/en/job/x/12465/     200 via the canonical /en/job/<slug>/12465/
jobber_md.py list   1342 job(s) over 7 API page(s) of 200; 1342 distinct id(s) — 1 342 emitted, the board states 1 342 — equal
```

*What it never gives:* the contact e-mail and telephone the API serves with
each job. *What 3996 counts is not measured.*

## Before the adapter — the country search that found it

**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('jobber.md', '/en/')   open, certain (the claude-user group)
GET https://jobber.md/en/              200 ×2 — «3996 current vacancies»
```
