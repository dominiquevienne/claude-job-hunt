# Board measurement — MojPosao (`mojposao.hr`, Croatia): the country's largest board (Alma Career), a Nuxt front served whole — **six job sitemaps declared by its rules hold 259 531 distinct `/posao/<uuid>/<slug>` addresses, far more than a live inventory: an archive, not a count**; `Crawl-delay: 1`; no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: mojposao.hr, www.mojposao.hr, www.moj-posao.net -->
<!-- script: none -->
<!-- countries: HR -->
<!-- content: measured · **`https://www.moj-posao.net/` and `https://www.mojposao.hr/` both land on `https://mojposao.hr/`, 200 ×2 (173 807 B, md5 moving), «MojPosao - Posao i savjeti za razvoj karijere», Nuxt (`/_nuxt/JobCard…`), adverts `/posao/<uuid>/<slug>` with «Prijava do <date>». Rules 559 B: `Crawl-delay: 1`, `*` refuses only tracking variants `/*?source=…`, `Sitemap: https://mojposao.hr/sitemap.xml` — an index of 9: `sitemap-job-1…6.xml` (50 000 × 5 + 9 531 `<url>`), position, company, location. **259 531 distinct addresses: the sitemaps keep expired adverts, so this is NOT the live count** (a vendor page reports «over 6,000 active ads», reported, not measured)** · 2026-12-07 -->
<!-- witness: none — the live count is not stated on the front; 259 531 is an archive · 2026-12-07 -->
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('mojposao.hr', '/')   open, certain (Crawl-delay: 1)
GET https://mojposao.hr/                        200 ×2
GET https://mojposao.hr/sitemap-job-{1..6}.xml  200 — 259 531 <url>, an archive
```

**A sitemap that keeps every advert since the beginning is not a sweep**: the
adapter's first line is the live list, and the sitemap is at most a
dereferencer by identifier.
