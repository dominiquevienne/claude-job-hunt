# Board measurement — ANOFM (`anofm.md`, Moldova): the National Employment Agency's site (Drupal), served, rules open — it publishes the vacancy counts (`Piata muncii … .docx`); the vacancy portal it points to is «angajat.md»; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: anofm.md, www.anofm.md -->
<!-- script: none -->
<!-- countries: MD -->
<!-- content: measured · **`https://anofm.md/` 200 ×2 (66 386 B, md5 349d14d6386b identical), nginx, «Home | Anofm site». Rules 2 141 B, `*` open on `/`. The agency publishes labour-market bulletins as `.docx` files («Piata muncii <date>.docx»); a search engine reports «11023» vacancies declared in its 6 March 2026 bulletin — reported, not measured** · 2026-12-07 -->
<!-- witness: none read on the site · 2026-12-07 -->
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('anofm.md', '/')   open, certain
GET https://anofm.md/              200 ×2
```

A bulletin is a count, not a list: the list is `angajat-md.md`.
