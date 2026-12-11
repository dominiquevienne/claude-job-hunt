# Board adapter — JOB-ALIO (`job.alio.go.kr`, Korea): the public institutions' recruitment system run by the Ministry of Economy and Finance — **read on its own list, 1895 recruitments in progress over 38 pages, the list numbers 1895**; no rules file (404); adapter `job_alio.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: job.alio.go.kr -->
<!-- script: job_alio.py -->
<!-- countries: KR -->
<!-- terms-read: no-clause · https://job.alio.go.kr/right.do · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1468): `/recruit.do` lists the recruitments in progress («진행중»), newest first, and numbers each row down from the total. Its search form posts with a CSRF token, but the list answers a plain GET: `?pageNo=N&pageSet=50`. `job_alio.py list` (23:05 UTC): 1895 rows over 38 pages, 1895 distinct — the first row numbers 1895, equal. Every row filled title, institution, region, contract type, posting date, deadline and status. One recruitment may announce several job series; it is one row. No contact on the row. `/robots.txt` 404 (absent, certain)** · 2026-12-07 -->
<!-- witness: the first row's number — the list's own count — against the distinct recruitments read · 2026-12-07 -->
**Shipped 2026-12-07 for #1468.** Measured 22:55–23:05 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /recruit.do                         200 — 10 rows, numbered from 1895, pager to 190
GET /recruit.do?pageNo=2&pageSet=50     200 — 50 rows, from 1845
job_alio.py list                        1895 rows over 38 pages — 1895 distinct, numbered 1895
```

*What it never gives:* the closed recruitments, the recruitment page and its
attachments, contacts.

## Before the adapter — the country search that found it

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

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

> «잡알리오 홈페이지에서 제공하는 공공데이터는 누구나 이용가능하고, 영리 목적의 이용을 포함한 자유로운 활용이 보장됩니다.»

In English: anyone may use the public data of this site, commercial use included. Information protected by the rights of
a third party is outside that permission. No robot is named.
