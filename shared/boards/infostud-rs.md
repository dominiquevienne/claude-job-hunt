# Board measurement — Poslovi Infostud (`poslovi.infostud.com`, Serbia): the country's leading private job board — **the declared client is served the list, no challenge: 2 596 ads in `__NEXT_DATA__`, 87 pages of 30 by the page's own pager**; adapter to build (#1948)

<!-- verified: 2026-12-09 -->

<!-- hosts: poslovi.infostud.com -->
<!-- script: none -->
<!-- countries: RS -->
<!-- content: measured · **`/oglasi-za-posao` (200, 530 382 B, 2026-12-09 14:05:45 UTC, Claude-User): `__NEXT_DATA__` → `initialSearchResults.totalPrimaryItems` 2596, 30 `jobs.primary` a page; page 87 (14:06:04Z) carries 16 — 86 × 30 + 16 = 2 596, equal; pages 1 and 2 share 0 ids; no challenge marker on any read** · 2026-12-09 -->
<!-- witness: the list's own `totalPrimaryItems` · 2026-12-09 -->

**Measured 2026-12-09 for Serbia's level «the lowest first»; issue #1948.** The address comes
from a web search, and the parent company's own site names it among its boards.

**The rules** (`/robots.txt`, 200, 4 152 B, 14:06:05Z): a `*` group, plus `jooblebot` and
`ShapBot` (`Crawl-delay: 10`, binding that crawler only). No group names Claude. `allowed()`
returns True, certain, on `/oglasi-za-posao`, `?page=2`, `?page=87` and an ad's path.
`Disallow: /?*` refuses the bare root with a query, not the list's pager. The login,
registration, CRM and employer-contact paths are refused, and none of them is read.

**The transport:** `/` and `/serbia-jobs` were read twice each. They return 200 with no `Just a
moment`, `cf_chl` or `challenge`. The two reads of `/` differ by one byte, and those of
`/serbia-jobs` are identical.

**The record**, per `jobs.primary[]` item: `id`, `title`, `companyName`, `location`,
`expirationDate` (`dd.mm.yyyy`) and `url` (`/posao/<slug>/<employer>/<id>`), plus `salary`
when shown. `hotSlot` repeats promoted ads and is not counted. `textAdSnippet`, `jobSummary`
and every application or contact field stay unread.

**The enumeration:** `?page=1..N`, as the page writes it, with N = ⌈`totalPrimaryItems` / 30⌉.
The adapter prints «emitted N, site states M».
