# Board adapter — JobTiger (`www.jobtiger.bg`, Bulgaria): a national generalist, server-rendered in **windows-1251**, read on its own list against its own count — **1319 postings read over the 110 pages its pager links, the list states «1319 активни обяви» — equal**; adapter `jobtiger.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.jobtiger.bg, jobtiger.bg -->
<!-- script: jobtiger.py -->
<!-- countries: BG -->
<!-- terms-read: personal-use · https://www.jobtiger.bg/stat_pages/agreement.php · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1482): `/obiavi-za-rabota/` states «1319 активни обяви от 100 компании» and serves 12 cards a page, paged by `?ln=2&_page=N` to page 110. `jobtiger.py list` (17:20 UTC): 1319 cards over 110 of the 110 pages the pager links, 1319 distinct postings — the list states 1319, equal. windows-1251 honoured by `_decode`. Cards carry title, employer, place, date; no contact. Rules: `*` open on the list; `ClaudeBot` named with `Crawl-Delay: 10`, which the guard applies to our client — about 18 minutes a run** · 2026-12-07 -->
<!-- witness: the list's own «N активни обяви» against the distinct postings read · 2026-12-07 -->
**Shipped 2026-12-07 for #1482.** Measured 17:05–17:20 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /obiavi-za-rabota/                 200 — «1319 активни обяви», pager to _page=110
GET /obiavi-za-rabota/?ln=2&_page=110  200 — the last page
jobtiger.py list                       1319 cards over 110 of 110 pages — 1319 distinct, states 1319
```

*What it never gives:* the posting page, contacts. The job sitemap
(1 229 addresses at 06:45 UTC) is not walked: the list carries the record.

## Before the adapter — the country search that found it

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

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

> «Използването на съдържанието на сайта е разрешено единствено за некомерсиални цели.»

In English: the content may be used for non-commercial purposes only. Feeding a database for a commercial purpose is forbidden.
Programs are named only for the application form, which a CAPTCHA protects and which this plugin never fills.
