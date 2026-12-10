# Board adapter — JobKorea (`www.jobkorea.co.kr`, Korea): the largest private Korean board, its rules naming `Claude-User` — read through its own keyword search, **readable by query, not whole**: «python» states 2 114, 20 a page, a run reads to its cap and names the rest; adapter `jobkorea.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.jobkorea.co.kr, jobkorea.co.kr -->
<!-- script: jobkorea.py -->
<!-- countries: KR -->
<!-- terms-read: personal-use · https://www.jobkorea.co.kr/service/ProvisionGG · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1471), READABLE BY QUERY, NOT WHOLE: the rules (4 974 B) give `Claude-User` its own group — `/` open, account, login and recruiter paths refused; `/Search/`, `/recruit/joblist` and `/Recruit/GI_Read/<n>` open, certain. `/Search/?stext=python&tabType=recruit&Page_No=N` states «총 2,114 건» (17:00 UTC; the title says 2 116, the in-page figure is taken) and serves 20 `CardJob` cards a page. `jobkorea.py list --keyword python --max-pages 3` (17:05 UTC): 60 distinct postings, 2 054 named as beyond the cap. Every run prints «a keyword's view of JobKorea, not the board». Cards carry title, employer, place, sectors, career; no contact** · 2026-12-07 -->
<!-- witness: the search's own «총 N 건» against the distinct postings read, the part beyond --max-pages named — 60 of 2 114 for `python` at 3 pages on 2026-12-07 17:05 UTC; never a count of the board · 2026-12-07 -->
**Shipped 2026-12-07 for #1471 — readable by query, not whole.** Measured
16:58–17:10 UTC by the declared client, the adapter itself, through `_gated`:

```
robots.txt  User-agent: Claude-User (with Claude-SearchBot, MistralAI-User, …) — / open; /login/, /user/, /my/, /corp/, /RecrtMng/ refused
GET /Search/?stext=python&tabType=recruit&Page_No=1   200, 403 250 B — «총 2,114 건», 20 CardJob cards
jobkorea.py list --keyword python --max-pages 3       60 read of 2 114 — 2 054 beyond the cap, named
```

Like Saramin (#1472), the board is read a question at a time: 204 155
postings are not a sweep. *What it never gives:* the board as a whole, the
posting page, contacts.

## Before the adapter — the country search that found it

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.jobkorea.co.kr', '/')   open, certain (the claude-user group)
GET https://www.jobkorea.co.kr/              200 ×2
```
