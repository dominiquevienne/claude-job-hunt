# Board measurement — MojPosao (`www.mojposao.ba`, Bosnia and Herzegovina): Alma Career's Bosnian board (sister of `mojposao.md` in Croatia), a Nuxt front served (172 KB), rules open, a sitemap declared; `kolektiv.ba`, which the country page saw redirect here, now fails TLS (certificate for another name); no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: www.mojposao.ba, mojposao.ba, kolektiv.ba -->
<!-- script: none -->
<!-- countries: BA -->
<!-- content: measured · **`https://www.mojposao.ba/` 200 ×2 (171 520 B, md5 b499c7a61841 / 4d9553fcc9df), «MojPosao.ba - Posao i savjeti za razvoj karijere», no count in the markup. Rules 563 B, `*` open, `Sitemap: https://www.mojposao.ba/sitemap.xml`. `https://kolektiv.ba/` fails on two reads: `CERTIFICATE_VERIFY_FAILED: Hostname mismatch`** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.mojposao.ba', '/')   open, certain
GET https://www.mojposao.ba/              200 ×2
GET https://kolektiv.ba/                  SSL: Hostname mismatch ×2
```

Its Croatian sister's sitemaps were an archive, not a live count
(`mojposao.md`): the same is to be checked here before any sweep.
