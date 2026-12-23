# Board adapter — Port of Belize Limited, «Vacancies» (`portofbelize.com`, Belize): the port operator's own vacancy posts, a single employer — **3 posts on 2026-12-22, published 2025-07-28 to 2026-08-13, 3 emitted**; adapter `portofbelize.py` (#2694)

<!-- verified: 2026-12-22 -->

<!-- hosts: portofbelize.com -->
<!-- script: portofbelize.py -->
<!-- countries: BZ -->
<!-- terms-read: none-found · https://portofbelize.com/ · 2026-12-22 -->
<!-- content: measured · **`portofbelize.py list`, 2026-12-22 09:22:01–09:22:06Z, exit 0, under Claude-User — the «Vacancies» category, 1 page, no further page linked: 3 posts, 3 emitted, 0 unreadable, 0 undated; published 2026-08-13, 2026-03-06 and 2025-07-28.** The category states no count and its posts no closing date: they are emitted with their dates, and the newest is four months old · 2026-12-22 -->
<!-- witness: the category's own posts, with no pager linked, against the distinct post paths read · 2026-12-22 -->
<!-- route: http · 3 · 2026-12-22 -->

**What it is:** Port of Belize Limited runs the main cargo and cruise port in Belize City. It files its vacancy
announcements as WordPress posts under a «Vacancies» category, next to notices to shareholders and auctions. Found
on 2026-12-22 by the same web search as Belize Job Hub (#2689), during the coverage pass on Belize. Issue #2694.

**Why a single employer gets an adapter:** every board gets one (standing rule), and the port is one of the larger
employers in Belize City. The adapter reads only the category, so a new post appears on the next run.

## The rules, the terms and the name we send

- **Rules** (`robots.txt`, 2026-12-22 09:20:50Z): HTTP 200, 117 B, md5 `a60ccb285e06`. `*` refuses only `/wp-admin/`
  and declares `wp-sitemap.xml`. `allowed()` opens `/` and `/index.php/category/vacancies/`, `certain: True`. No
  `Crawl-delay` (`crawl_delay: None`); the adapter waits 2 s between requests. The request goes out under
  **Claude-User**.
- **Terms** (read from `/`, 2026-12-22 09:21:04Z, 200, 134 201 B): no terms page is linked. The footer reads «Privacy
  Policy» as plain text, not as a link: `none-found`.

## The route

`/index.php/category/vacancies/` (2026-12-22 09:21:15Z, 200, 86 615 B) lists the posts filed under «Vacancies»: for
each, the title, the post page and `<time class="entry-date" datetime=…>`. It links no further page today. When it
does (`…/vacancies/page/<n>/`), the adapter reads the lowest-numbered page linked and not yet read, so no path is
composed. Only the category and its pages are requested: a post page, the feed, a query string or another host is
never sent.

**The record:** the post path as id, the title, «Port of Belize Limited» as employer, the publication time and the
excerpt the category shows. A post's closing date, when there is one, lives in its own page, which is not read; no
post is dropped as expired.
