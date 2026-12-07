# Board measurement — DEV.bg (`dev.bg`, Bulgaria): the IT community's job board — **the root answers 429 «Too Many Requests» on the first read and the second**, a rate limit, not a challenge; the 124-byte rules file is served and open; nothing of the board read; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: dev.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: indeterminate · **`https://dev.bg/` 429 ×2 (267 B, md5 9cd5b0b89ecb identical, `server: cloudflare`), «429 Too Many Requests — The user has sent too many requests in a given amount of time», on the first request of the session; `/robots.txt` 200 (124 B), `*` open on `/`** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('dev.bg', '/')   open, certain
GET https://dev.bg/              429 ×2 «Too Many Requests»
```

A 429 on a first request is a limit aimed at the client class; a slower
control read is the next measure.
