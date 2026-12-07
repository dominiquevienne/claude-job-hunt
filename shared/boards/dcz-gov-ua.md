# Board measurement — Державна служба зайнятості (`www.dcz.gov.ua`, Ukraine): the State Employment Service's site, served — **its `/robots.txt` answers the home page itself (200, 73 515 B, the same bytes), so there are no rules to read**; the vacancy list is unmeasured; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.dcz.gov.ua, dcz.gov.ua -->
<!-- script: none -->
<!-- countries: UA -->
<!-- content: measured · **`/` 200 ×2 (73 515 B, md5 be069e50fc75 identical), nginx, «Державна служба зайнятості». `/robots.txt` answers 200 with the same 73 515 bytes — a router serving the home page for an unknown path: `_robots.allowed` → open, `certain: False` (state `unrecognised`). No count stated** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.dcz.gov.ua', '/')   open, certain False (the rules path serves the home page)
GET https://www.dcz.gov.ua/              200 ×2
```

The vacancy search route is the next measure.
