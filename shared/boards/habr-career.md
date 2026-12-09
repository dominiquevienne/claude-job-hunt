# Board measurement — Хабр Карьера (`career.habr.com`, Russia): the IT job board of Habr, outside the hh network — **the declared client is served with no challenge: 1 854 vacancies, a server-rendered list with the page's own pager**; adapter to build (#1964)

<!-- verified: 2026-12-09 -->

<!-- hosts: career.habr.com -->
<!-- script: none -->
<!-- countries: RU -->
<!-- content: measured · **`/vacancies` (200, 273 309 B, 2026-12-09 14:52:55 UTC, Claude-User): `meta.totalResults` 1854, `perPage` 25, 25 distinct `/vacancies/<id>` on page 1, pager `/vacancies?page=N&type=all`; `/` 200 ×2, no challenge marker** · 2026-12-09 -->
<!-- witness: the list's own `meta.totalResults`, and the home page's «Сейчас на сайте 1854 вакансии» · 2026-12-09 -->

**Measured 2026-12-09 for Russia's level 2; issue #1964.** Russian reviews of job boards list
Хабр Карьера among the main boards. **The hh network is excluded (owner, 14.09)**, and this
host is not part of it.

**The rules:** `allowed()` returns True, certain, `*`, on `/` and `/vacancies`. There is no
crawl-delay.

**Never read:** the résumé side. The home page's sentence also counts résumés, and none is
touched.

**Avito, the same minutes:** `www.avito.ru/` answers 429 ×2, «Доступ ограничен: проблема с IP»,
a block page with a captcha. That is an anti-bot, so there is no route.
