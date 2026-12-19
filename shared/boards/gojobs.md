# Board adapter — 나라일터 Narailteo (`www.gojobs.go.kr`, Korea): the Ministry of Personnel Management's portal for central and local government posts — **its list `/apmList.do` is served whole again on 2026-12-19 and pages by a plain GET; `gojobs.py` reads it newest first, ten rows a page, and never opens an advert**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.gojobs.go.kr -->
<!-- script: gojobs.py -->
<!-- countries: KR -->
<!-- terms-read: none-found · https://www.gojobs.go.kr/mainIndex.do · 2026-12-11 -->
<!-- content: measured · **`gojobs.py list`, 2026-12-19 10:45:40–10:47:49 UTC, exit 0, 30 requests (the default `--pages 30`): 300 rows, 300 distinct, posted 2026-12-15 to 2026-12-19, 29 past their closing date, 0 that do not read, 271 emitted — 63 of them results notices, which the adapter now sets aside** · 2026-12-19 -->
<!-- content: measured · **`https://www.gojobs.go.kr/` 200 ×2 (283 B, md5 d6f5f6368276 identical), «나라일터», `document.location.href="/mainIndex.do"`; `/mainIndex.do` 200 (130 334 B), no count in the markup. Rules 69 B: one group, `User-agent : Googlebot`, `Disallow: /../../search/search.do` — no `*` group and no record for this project: `_robots.allowed` → open, certain** · 2026-12-07 -->
<!-- witness: none — 300 is the number of rows read, not the size of the board; the pager names page 20 360 · 2026-12-19 -->

**No terms of use found**, read in a tab once the page was whole, 2026-12-11 at 05:54Z: of 104 named links and buttons, one leads to a legal page, the privacy policy (개인정보처리방침). None leads to terms (약관) or a copyright policy (저작권); the footer only says «ALL RIGHTS RESERVED».

## The adapter

**The reading (2026-12-19, `code-europe`, #1469):** `/apmList.do` and `?pageIndex=2` once each (10:42:35 and 10:42:55Z), the list script `/jsp/apm/apmListNew.js` once (10:43:50Z), then one run of `gojobs.py list`. No advert page was opened.

**The route.** On 2026-12-08 the page was cut in the middle of a tag (128 774 B, twice, for a browser too). On 2026-12-19 it is served whole: 183 757 B ending in `</html>`, a table of ten rows with 번호 · 공고명 · 기관명 · 공고게시일 · 접수마감일 · 조회 (number, title, organisation, posted, closing, views). `GET /apmList.do?pageIndex=N` serves the next pages with no POST, cookie or header. The pager names page 20 360, old postings included, newest posted first.

**What the adapter does with it.**
- The key is the `empmnsn` of `fn_apmView('020', '<id>')`. An advert opens by a form POST (`apmView.do` with `searchJobsecode` and `empmnsn`); the address emitted carries the same two fields as a query string, and **it has not been opened by this project**: «조회» counts the visits, and the views are not emitted.
- A row past its closing date is not emitted; a row still open is, whatever its age. A **results notice** — «합격자» (the people who passed) or «결과 안내» in the title — is not a post and is set aside: 63 of the 271 open rows on 2026-12-19.
- The walk stops at the first page whose every row was posted more than `--max-age` days ago, or after `--pages` (30). **On 2026-12-19, 30 pages covered five posting days** (2026-12-15 to 12-19, 80 to 93 rows a day): a deeper first sweep needs a larger `--pages`.
- The icon's label goes in `field`: 국가 (national, 143 of 271), 교육 (education, 54), 지자체 (local government, 40), 공공 (public bodies, 33).
- `--query` goes through the shared `_adverts.wanted`, which keeps Hangul since #2481 (before, it folded every non-Latin word to nothing and rejected everything). A query of punctuation alone is an error, before any request.
- A first page without a whole result table is a misreading (exit 2); a later page that does not read ends the walk as partial (exit 6).

**Found by the Korea search of #1376 (a country never searched) — the hosts
the country page already named first, then two searches — measured 2026-12-07
06:18–06:32 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1376; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.gojobs.go.kr', '/mainIndex.do')   open, certain (rules addressed to Googlebot only)
GET https://www.gojobs.go.kr/               200 ×2 — a redirect page
GET https://www.gojobs.go.kr/mainIndex.do   200
```
