# Board adapter — 고용24 Work24 (`www.work24.go.kr`, Korea): the Ministry of Employment and Labor's portal, «채용공고 수 130,428 건» stated — **read by keyword through its own detailed search, «python»: 488 read, the search states 488**; a portal of portals, each row naming the board it came from; adapter `work24.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.work24.go.kr, work24.go.kr -->
<!-- script: work24.py -->
<!-- countries: KR -->
<!-- terms-read: personal-use · https://www.work24.go.kr/cm/c/d/0130/retrieveUtzeStpt.do · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1466): the detailed search `/wk/a/b/1200/retriveDtlEmpSrchList.do` answers a plain GET; without a keyword it lists the whole board («검색건수 129,978 건», 10 a page), so the adapter reads it by keyword — `srcKeyword`, `resultCnt=50`, `pageIndex`, newest first. `work24.py list --keyword python` (22:55 UTC): 488 read over 10 pages, the search states 488 — equal; `--max-pages 20` by default, what lies beyond said, not read. Each row names its provider («정보제공처»): on the first 50 «python» rows, 원티드 31, 고용24 10, 사람인 3, 중소벤처기업진흥공단 3, 잡코리아 1, 인크루트 1, 공채속보 1 — the id is the source code with the number. 22 of the 50 rows are «상시» or «채용시까지», with `2099-…` in their script and no printed deadline: `until_filled` true. Rows carry employer, pay, experience, education, schedule, place, registration date; no contact. Rules: an orphan `Allow: /`, then `*` refusing `/cm/common/`, `/sa/`, `/ei/` and the unified search post route** · 2026-12-07 -->
<!-- witness: the search's own «검색건수 N 건» against the distinct rows read; a keyword's view, not the board · 2026-12-07 -->
**Shipped 2026-12-07 for #1466.** Measured 22:45–23:00 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /wk/a/b/1200/retriveDtlEmpSrchList.do?keyword=python                     200 — keyword ignored, «검색건수 129,978 건»
GET /wk/a/b/1200/retriveDtlEmpSrchList.do?srcKeyword=python&resultCnt=50     200 — «검색건수 488 건», 50 rows
work24.py list --keyword python                                              488 read over 10 pages — 488 stated, equal
```

*What it never gives:* the board whole (a keyword's view, said in every
run), the vacancy page, contacts. A posting syndicated from JobKorea or
Saramin appears here too, under its provider's code.

## Before the adapter — the country search that found it

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.work24.go.kr', '/cm/main.do')   open, certain
GET https://www.work24.go.kr/                        200 ×2 via /cm/main.do — «채용공고 수 130,428 건»
```

## What the terms of use say

Read on 2026-12-11, at the address in this card's header, in a tab: the paragraphs that forbid or limit something, not every line.

Article 17 forbids

> «서비스를 이용하여 얻은 정보를 한국고용정보원의 사전 승낙없이 이용자의 이용이외의 목적으로 복제하거나 이를 출판, 방송 등에 사용하거나 제3자에게 제공하는 행위»

In English: copying information obtained from the service for a purpose other than the user's own use, publishing it or
giving it to others, without prior consent. Article 14-2 lets the service close access in seven cases, two of which name
automatic means:

> «사전 허락 없이 자동화된 수단을 이용하여 개인정보를 스크래핑하는 행위»

> «사전 허락 없이 자동화된 수단을 이용하여 서비스에 로그인을 시도 또는 로그인 하는 행위»

In English: scraping personal information, and logging in, by automatic means without prior permission. The same article
names excessive traffic, changing addresses and getting round a CAPTCHA. **The reading applied:** the two clauses on
automatic means are about personal data and accounts. `work24.py` reads public adverts without an account, emits no
recruiter's name or number, and leaves at least one second between two requests. The copyright page, read the same day,
allows non-commercial reuse with the source named.
