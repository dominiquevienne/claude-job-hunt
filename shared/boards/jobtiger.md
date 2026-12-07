# Board measurement — JobTiger (`www.jobtiger.bg`, Bulgaria): a national generalist, server-rendered in **windows-1251**, **1 229 adverts `/obiavi-za-rabota/<slug>-<id>` in the job sitemap its rules declare**; `ClaudeBot` named with `Crawl-Delay: 10`, `*` open; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.jobtiger.bg, jobtiger.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: measured · **`/` 200 ×2 (133 739 B, md5 81e3339faa6a / dbbb29cc4195), Apache, `charset=windows-1251` (the title is mojibake under UTF-8 — a decoder must honour the declared charset). Rules 2 845 B: `ClaudeBot` named with `Crawl-Delay: 10` and a repeated `Disallow` list, `Claude-User` not named, `*` open on `/`; three sitemaps declared — `sitemap_jobs_0.xml` 200 (267 832 B) holds **1 229 `<url>`**, `/obiavi-za-rabota/<slug>-<id>`** · 2026-12-07 -->
<!-- witness: none — the front states no count; 1 229 is the sitemap's · 2026-12-07 -->
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.jobtiger.bg', '/')   open, certain
GET https://www.jobtiger.bg/                               200 ×2 (windows-1251)
GET https://www.jobtiger.bg/sitemaps/sitemap_jobs_0.xml    200 — 1 229 <url>
```
