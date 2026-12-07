# Board measurement — JOB-ALIO (`job.alio.go.kr`, Korea): the public institutions' recruitment system run by the Ministry of Economy and Finance — the root is a meta-refresh to `/main.do`, which is served; no rules file (404); no count on the front; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: job.alio.go.kr -->
<!-- script: none -->
<!-- countries: KR -->
<!-- content: measured · **`https://job.alio.go.kr/` 200 ×2 (547 B, md5 9d37f7284c74 identical), «기획재정부 | 공공기관 채용정보 시스템», a `<meta http-equiv="refresh">` and `window.location` to `/main.do`; `/main.do` 200 (6 882 B), «공공기관 채용정보시스템», no count in the markup. `/robots.txt` 404 (absent, certain)** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('job.alio.go.kr', '/main.do')   open, certain (404: no rules file)
GET https://job.alio.go.kr/          200 ×2 — a redirect page to /main.do
GET https://job.alio.go.kr/main.do   200
```
