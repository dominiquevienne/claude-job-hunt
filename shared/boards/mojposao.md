# Board adapter — MojPosao (`mojposao.hr`, Croatia): the country's largest board (Alma Career), read through the search route its Nuxt front calls — **1 136 jobs emitted against the 1 136 the API states and the 1 136 its own search page states**; the six job sitemaps (259 531 addresses) are an archive, not a count; adapter `mojposao.py --portal hr`

<!-- verified: 2026-12-07 -->

<!-- hosts: mojposao.hr, www.mojposao.hr, www.moj-posao.net -->
<!-- script: mojposao.py -->
<!-- countries: HR -->
<!-- terms-read: no-clause · https://mojposao.hr/info/uvjeti-koristenja · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1446): `mojposao.py --portal hr` calls `https://www.mojposao.hr/api/proxy/jobs/search?page=N` with `x-app: mojposao.hr` (the header the front sends; the Bosnian instance is `mojposao-ba.md`). 15:25 UTC: `total: 1136` over 12 pages, 1 136 distinct ids emitted — equal — and the search page's own store (`__NUXT_DATA__`, `totalItems`) states 1 136 the same minute. Zagreb first among the places, Kaufland Hrvatska first among employers; 6 jobs carry `organization: "incognito"` — an employer kept anonymous, emitted with `employer_hidden`. The six `sitemap-job-*.xml` (259 531 addresses) are an archive and are not read. Rules 559 B: `Crawl-delay: 1`, a few `?source=` variants refused** · 2026-12-07 -->
<!-- witness: the API's own `total` against the distinct ids emitted, and the search page's `totalItems` against the API — 1 136 = 1 136 = 1 136 on 2026-12-07 15:25 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1446.** Measured 15:22–15:30 UTC by the declared
client, the adapter itself, through `_gated` (#1607):

```
GET https://www.mojposao.hr/api/proxy/jobs/search   x-app: mojposao.hr — 200, total 1136, totalPages 12
GET https://www.mojposao.hr/pretraga-poslova        200 — __NUXT_DATA__ totalItems 1136
mojposao.py list --portal hr   1136 over 12 pages, 1136 distinct — equal; the search page states 1136 too
```

One card per country instance of the network, one script (#1102): this card
is Croatia, `mojposao-ba.md` is Bosnia. *What it never gives:* the archive in
the sitemaps, the name of an «incognito» employer, contacts (`ad` scrubs
them).

## Before the adapter — the country search that found it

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
