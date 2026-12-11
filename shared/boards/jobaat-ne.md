# Board measurement — Jobaat, Niger (`jobaat.com` `/ne/`, Niger): the aggregator's Niger index declares a posts member — **which answers 503, then times out**; the page had read 10 posts on 2026-09-04; indeterminate, a measure to redo

<!-- verified: 2026-12-07 -->

<!-- hosts: jobaat.com -->
<!-- script: none -->
<!-- countries: NE -->
<!-- terms-read: none-found · https://jobaat.com/ · 2026-12-11 -->
<!-- content: indeterminate · **`https://jobaat.com/ne/sitemaps.xml`: a read timeout, then 200 (477 B, md5 546f91db7631) with four members, `pages`, `categories`, `cities`, `posts`. `/ne/sitemaps/posts.xml`: 503 (468 B), then a read timeout. Rules open. The country page had read 10 posts on 2026-09-04, the latest of 2026-06-24. Same host as cards jobaat-dj and jobaat-ly, issue #1539** · 2026-12-07 -->
<!-- witness: the index's own members · 2026-12-07 -->
**Found by the Niger search of #1382 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:42–08:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1382; no composed
host names. *A measurement, not an adapter.*

```
GET https://jobaat.com/ne/sitemaps.xml         timeout, then 200 — 4 members
GET https://jobaat.com/ne/sitemaps/posts.xml   503, then timeout
```
