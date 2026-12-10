# Board adapter — Jobfinder.lu (`www.jobfinder.lu`, Luxembourg): «The jobboard from Luxembourg», a Next.js list read from `__NEXT_DATA__` — `?page=N` is cumulative, so one request holds **all 337 offers, and the board states 337**; adapter `jobfinder_lu.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.jobfinder.lu -->
<!-- script: jobfinder_lu.py -->
<!-- countries: LU -->
<!-- terms-read: personal-use · https://www.jobfinder.lu/terms · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1428): `/en/jobs` carries its react-query state in `__NEXT_DATA__` — `{offers: [20], meta: {hits: 337, facet}}` — and `?page=N` is a «load more», not a page: `?page=2` served 40 offers from offset 0, `?page=17` and `?page=18` the same 337. `jobfinder_lu.py list` reads page one for `hits`, then asks once for `?page=ceil(hits/20)`: 337 offers, 337 distinct ids, equal to the `hits` 337 and the `facet.status.online` 337 (run 11:00 UTC). The contract facets (Permanent 296, Fixed term 33, Freelance 0, Student job 0, Other 8) sum to 337: they partition the list (working time too, 284 + 49 + 4; categories, 757, do not). The list gives id, title (one language slot filled: `en` 180, `fr` 77, `de` 64, `lb` 16 — a slot, not a language), company, dates; no place, no contract. `ad` reads `/en/jobs/<24-hex>` (no `JobPosting`): description, hours per week, fixed-term months, filters named through `/en/jobs`. The company object carries a postal address, a telephone and an e-mail — never emitted; the description's e-mail addresses and numbers are replaced by markers. Rules 117 B (`Disallow: /backoffice/*`), no sitemap** · 2026-12-07 -->
<!-- witness: the board's own `meta.hits`, printed by `jobfinder_lu.py` beside the distinct ids — «337 emitted, the board states 337 — equal» on 2026-12-07 11:00 UTC; the contract facets sum to the same 337 · 2026-12-07 -->
**Shipped 2026-12-07 for #1428.** Measured 10:56–11:01 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://www.jobfinder.lu/robots.txt     200, 117 B — Disallow: /backoffice/* ; Allow: /
GET https://www.jobfinder.lu/en/jobs        200 — 20 offers, meta.hits 337, contract facets summing to 337
GET https://www.jobfinder.lu/en/jobs?page=2   200 — 40 offers, offset 0 (cumulative)
GET https://www.jobfinder.lu/en/jobs?page=17  200, 1 253 666 B — 337 offers, 337 distinct ids
GET https://www.jobfinder.lu/en/jobs/6b1187bff8326cc78f23f4b2   200 — the offer and its company in __NEXT_DATA__
jobfinder_lu.py list   337 offer(s) in `?page=17`; 337 distinct id(s) — 337 emitted, the board states 337 — equal
```

*What it never gives:* recruiter contacts. The company's `contact` object
(postal address, telephone, e-mail) is never emitted, and the description's
e-mail addresses and telephone numbers are replaced by markers; a postal
address written in the text stays, as with every adapter that uses this scrub.

## Before the adapter — the country search that found it

**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.jobfinder.lu', '/en/jobs')   open, certain
GET https://www.jobfinder.lu/                     200 ×2 via /en/jobs
GET https://www.jobfinder.lu/jobs/6b1187bff8326cc78f23f4b2   200, no JobPosting
```
