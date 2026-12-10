# Board adapter — RecruitIreland (`www.recruitireland.com`, Ireland): shipped as `recruitireland.py` — **`/search/jobs` and the 22 pages its pager writes, 308 emitted; the pages show 308 adverts against the heading's «321 jobs found»**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.recruitireland.com -->
<!-- script: recruitireland.py -->
<!-- countries: IE -->
<!-- content: measured · **`recruitireland.py list`, 2026-12-09 20:13:14–20:15:00Z, exit 0: 22 pages read as the pager wrote them, 0 unread; 308 distinct, 0 repeated, 0 unread cards; the pages show 308 distinct adverts (save links); 308 emitted; the page states «321 jobs found».** A first run at 2 s (20:09:40–20:10:23Z) drew HTTP 429 on pages 15 and 16. Earlier measurement (#2011, ab): `/search/jobs` 200, 312 354 B, 16:54:10Z, Claude-User, no challenge · 2026-12-09 -->
<!-- witness: the board's own «321 jobs found» — 13 more than its pages show · 2026-12-09 -->

**What it is:** the Irish Times group's job board.

**The rules:** both tokens fall under `*`, which allows `/search/jobs` and the adverts. Never asked:
`/account/…` (save, sign-in), `/employer/…` and CV pages, all refused in `gate()` before any
request.

**The route:** `/search/jobs` prints «N jobs found» and 15 cards a page, and writes its pager
`?query=&page=N`, up to 22. The walk follows the pages written; no number is composed. **5 s between
requests.** At 2 s the host answered HTTP 429 on pages 15 and 16. A 429 page is named as unread
and not retried, and the run exits partial (6).

**The count:** every advert a page shows carries a «save» link (`/account/job/<id>/save`, never
followed). The adapter reconciles those ids with the cards it reads, page by page. **On 2026-12-09
the 22 pages showed 308 distinct adverts against the heading's 321, and every one of them was read.**
The gap of 13 is the board's: its count is larger than its list. The run line prints both numbers.

**The record** comes from the card. Each field sits next to the icon the board gives it: place,
workplace, hours, salary as shown, and the age as shown («1 hour ago»). The employer is the logo's
`alt`. **The excerpt is never emitted.** The board writes no close date, so a listed advert is taken
as open. No advert page is opened.
