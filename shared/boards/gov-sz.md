# Board measurement — Government of Eswatini, Civil Service vacancies (`www.gov.sz`, Eswatini): the government portal, where the Civil Service Commission publishes its external adverts as Word files — **the portal times out on two reads**; the State as employer; indeterminate, a measure to redo

<!-- verified: 2026-12-07 -->

<!-- hosts: www.gov.sz, gov.sz -->
<!-- script: none -->
<!-- countries: SZ -->
<!-- terms-read: unreadable · https://www.gov.sz/ · 2026-12-10 -->
<!-- content: indeterminate · **`https://www.gov.sz/`: `URLError: timed out` on two reads at 25 s (09:00–09:04 UTC), and again on two reads at 60 s (14:57 and 15:00 UTC, #1582); the rules file times out too (`no-rules-timeout`, `certain: False`). Four reads, four timeouts: the portal does not answer this client — indeterminate, not closed. A search returned adverts under `/images/Public Service/` and `/images/CSC/` as `.doc` files (dated 2025)** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The terms were not read**, 2026-12-10: No answer: a tab never finished loading either. Read them before any script.

**Remeasured 2026-12-07 for #1582 — still no answer.** By the declared
client, `bin/fetch-body.py --timeout 60`, two reads:

```
rules file                      no-rules-timeout (not certain)
GET https://www.gov.sz/   14:57:44 UTC  URLError: timed out (60 s)
GET https://www.gov.sz/   15:00:39 UTC  URLError: timed out (60 s)
```

Nothing is concluded beyond that: indeterminate, not closed, and not probed
further. No adapter until the portal answers.

**Found by the Eswatini search of #1385 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:59–09:05 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1385; no composed
host names. *A measurement, not an adapter.*

```
GET https://www.gov.sz/   timeout ×2
```
