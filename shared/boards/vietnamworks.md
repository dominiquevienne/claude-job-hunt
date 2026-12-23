# Board adapter — VietnamWorks (`www.vietnamworks.com`, Vietnam): a national job board — **`vietnamworks.py` reads the open jobs newest first through the search route the page's own bundle calls, `POST ms.vietnamworks.com/job-search/v1.0/search`, 50 a page, to a declared page bound: partial by design**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.vietnamworks.com, ms.vietnamworks.com -->
<!-- script: vietnamworks.py -->
<!-- countries: VN -->
<!-- terms-read: competing-use · https://www.vietnamworks.com/thoa-thuan-su-dung · 2026-12-13 -->
<!-- content: measured · **`vietnamworks.py list`, 2026-12-22 15:36:58–15:38:03 UTC, exit 0, 20 pages of 50 newest first: 999 open jobs emitted (posted 2026-12-18 to 2026-12-22), 1 open job the site gives no address (2144365, a title it cannot slug) counted and named, 0 rows that do not read; the answer states 7 972 (`meta.nbHits`) on 160 pages; every row declares what left it (`contact:name` and `premises:street` on 976, `premises:street` alone on 23)** · 2026-12-22 -->
<!-- content: measured · **`/robots.txt` read (200, 1 080 B, 2026-12-09 06:55:01 UTC): `*` refuses profile, login, apply and ajax paths, declares `/sitemap/sitemap.xml`; that index lists 11 files, among them `/sitemap/jobs.xml` (06:55:20 UTC, 200, 1 764 804 B): 7 807 `<loc>` `/<slug>-<id>-jv`, every `lastmod` 2026-12-08 (a rebuild date, not a per-ad one); one ad page (200, 27 122 B) carries no JSON-LD and no job object — a Next.js shell whose `<meta name="description">` gives employer, title, place and «mức lương»** — where the page's data comes from is not yet read · 2026-12-09 -->
<!-- witness: the answer's own `meta.nbHits`, 7 972 on 2026-12-22, and the search page's `__NEXT_DATA__` `seoSearch.searchResultData.nbHits`, 7 972 at 15:25:55 UTC; a full walk (`--pages 160`) reached it: page 159 held the last 22 (15:29:23 UTC) · 2026-12-22 -->

**Shipped 2026-12-22 (#2745)** by the coverage order of 22.12 (Vietnam had three adapters: CareerLink in a tab, TopDev, Vieclam24h). The card had measured on 2026-12-09 a sitemap of 7 807 job URLs and an ad page that is a client-rendered shell, with «where the page's data comes from» left open. It is read now.

## The route

- **The search page** `/viec-lam` redirects to `/tim-viec-lam/tim-tat-ca-viec-lam` (15:25:55Z, 200, 360 410 B). It is Next.js: `__NEXT_DATA__` states the total (`seoSearch.searchResultData.nbHits` 7 972) and carries no row.
- **The page's own bundle** (its 40 `_next/static/chunks`, read 15:26:32–15:28:01Z) instantiates `msBaseUrl: "https://ms.vietnamworks.com"` and calls `POST /job-search/v1.0/search` with `Content-Type: application/json` and `X-Source: Page-Container`. **No `Authorization`, no token, no CSRF**: the routes that need a login (`/api-gateway/v1.0/save-job`, `/profile/…`) send `Bearer`, this one does not. A public POST is replayed under the owner's decision of 2026-12-14 (Q60).
- **The body** is the bundle's own: `{"query": "", "filter": [], "ranges": [], "order": [{"field": "approvedOn", "value": "desc"}], "hitsPerPage": 50, "page": N}`. The order is the bundle's `_formatOrderES("approvedOn", "desc")`; without one the list comes by the site's priority.
- **`X-Source` is not sent.** The route answered the same without it (15:29:23Z), and the label names the site's own page, which we are not.
- **`retrieveFields` is not sent.** With the bundle's field list the answer still carried every field, contacts included, and emptied `jobUrl`, `alias` and `canonical` on all 50 rows (15:29:46Z); the same order without it filled them (15:30:03Z).

## The rules

- `ms.vietnamworks.com/robots.txt` (15:28:19Z): **404**, `{"message":"no route matched with those values"}`: no rules, certain. `allowed()` is True on `/job-search/v1.0/search`.
- `www.vietnamworks.com/robots.txt` (15:25:46Z, 200, 1 103 B): `*` refuses profile, login, apply, ajax and print paths. The adapter asks for none of them, and opens no ad page.

## The record

`id`, `url` (the row's `jobUrl`, never opened), `title`, `employer`, `place` (the cities of `workingLocations`, once each), `level`, `salary` (as the site prints it, «Thương lượng» when negotiable), `posted` (`approvedOn`), `closes` (`expiredOn`).

- **Every row of the answer also carries `contactName`, `emailAddress` and the street address** (`address`, `workingLocations[].address`). None is copied. What left is declared: `withheld_fields` and `contacts_withheld` (#1321). Title and employer pass the shared scrub.
- **An anonymous ad has no employer**: the site writes «Vietnamworks' Client» (12 of 999).
- **A row past its `expiredOn` in Vietnam (UTC+7) is counted and not emitted.** None was, on 2026-12-22: the soonest closed that day at 23:59 local.
- **An ad the site gives no address is counted and named, not emitted.** 2144365, «高级区域销售经理»: a title the site cannot slug leaves `jobUrl` and `alias` empty and `canonical` «-2144365-jv». No address is composed for it, and it does not make the run partial.

## Partial by design

`--pages` (20 by default, the 1 000 newest) bounds the walk; the run says how many pages it read of the `nbPages` the answer states. 20 pages covered 2026-12-18 to 2026-12-22. The whole list is reachable: `--pages 160` reads it, at our 2 s a request.

## What the terms of use say

Read on 2026-12-13, in a tab («Thỏa Thuận Sử Dụng», linked from the footer): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

The company may refuse its service to those who run a recruitment website or application similar to its own for profit,
and to those who «Khai thác, sử dụng các thông tin được cung cấp bởi dịch vụ của Công ty» (exploit or use the information
its service provides) for another purpose. No robot is named. **The reading applied:** one person reading for their own
search runs no competing service.
