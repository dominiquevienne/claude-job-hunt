# Board measurement — PickJobs (`pick.jobs`, Croatia): a regional board (Croatia, Germany, Austria and more) EURES names for Croatia — server-rendered, **5 540 Croatian adverts in `/sitemap/hr/job-posts.xml`**, `/hr/poslovi/<category>/<slug>-<id>`; the rules name `ClaudeBot` with `Allow: /`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: pick.jobs -->
<!-- script: none -->
<!-- countries: HR -->
<!-- content: measured · **`/` 200 ×2 (133 663 / 133 900 B, md5 97092c9cb5f2 / 7f1404e6e075), Apache, «PickJobs - 100% posao»; adverts with a closing date and «Hrvatska». Rules 410 B: `ClaudeBot`, `ChatGPT-User`, `PerplexityBot` named with `Allow: /`; `*` open; `Sitemap: https://pick.jobs/sitemap.xml` — 54 per-language members (de, at, hr …); `/sitemap/hr/job-posts.xml` holds **5 540 `<url>`**, `/hr/poslovi/<category>/<slug>-<id>` — whether expired adverts stay is not measured** · 2026-12-07 -->
<!-- witness: none — the front states no count; 5 540 is the Croatian sitemap's · 2026-12-07 -->
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('pick.jobs', '/')   open, certain
GET https://pick.jobs/                         200 ×2
GET https://pick.jobs/sitemap/hr/job-posts.xml 200 — 5 540 <url>
```

`countries: HR` only — the instance exercised; the other languages' sitemaps
are declared and unread.
