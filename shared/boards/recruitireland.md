# Board adapter — RecruitIreland (`www.recruitireland.com`, Ireland): shipped as `recruitireland.py` — **`/search/jobs` and the pages its pager writes; adverts shown as more than 60 days old are set aside — 298 read, 201 emitted, 97 set aside, against the heading's «309 jobs found»**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.recruitireland.com -->
<!-- script: recruitireland.py -->
<!-- countries: IE -->
<!-- terms-read: no-clause · https://www.recruitireland.com/legal · 2026-12-10 -->
<!-- content: measured · **`recruitireland.py list`, 2026-12-10 07:59:07–08:01:19Z (one run after the other for the three boards of the 60-day cut), exit 0: 21 pages, 0 unread; 298 distinct, all that the pages show; 97 posted more than 60 days ago, set aside; 201 emitted; the page states «309 jobs found».** Before the cut: **`recruitireland.py list`, 2026-12-09 20:13:14–20:15:00Z, exit 0: 22 pages read as the pager wrote them, 0 unread; 308 distinct, 0 repeated, 0 unread cards; the pages show 308 distinct adverts (save links); 308 emitted; the page states «321 jobs found».** A first run at 2 s (20:09:40–20:10:23Z) drew HTTP 429 on pages 15 and 16. Earlier measurement (#2011, ab): `/search/jobs` 200, 312 354 B, 16:54:10Z, Claude-User, no challenge · 2026-12-10 -->
<!-- witness: the board's own «321 jobs found» — 13 more than its pages show; «309» against 298 on 2026-12-10 · 2026-12-10 -->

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
`alt`. **The excerpt is never emitted.** The board writes no close date and keeps old adverts listed: a third of
them are shown as 3 to 9 months old. **An advert posted more than `--max-age` days ago (60 by default) is counted
apart and not emitted.** «N weeks ago» is read as 7N days, «N months ago» as 30N+29, so «1 month» is emitted and
«2 months» is not. No advert page is opened.
