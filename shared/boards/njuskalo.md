# Board measurement — Njuškalo (`www.njuskalo.hr`, Croatia): the national classifieds site — the root is served, **its `robots.txt` is answered by a redirect to an anti-bot validation host (ShieldSquare, `validate.perfdrive.com`)**, so its rules are unread today where the country page had read 6 997 bytes; the employment category is unmeasured; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.njuskalo.hr, njuskalo.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- content: indeterminate · **`/` 200 ×2 (127 293 / 126 853 B, md5 c2139f15e113 / 7e94ccee2e03), nginx, «Njuskalo.hr oglasnik», classified adverts `/<category>/<slug>-oglas-<id>`; no employment link found on the front. `/robots.txt` answers a redirect to `validate.perfdrive.com` (a ShieldSquare validation page, 200): `_robots.allowed` → open, `certain: False` — the rules were read from the validator, not from the host** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.njuskalo.hr', '/')   open, certain False (rules read from the validator)
GET https://www.njuskalo.hr/              200 ×2
GET https://www.njuskalo.hr/robots.txt    → validate.perfdrive.com (anti-bot)
```

An anti-bot answer on the rules file is consigned, never defeated (borne 2);
the employment category is the next measure.
