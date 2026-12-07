# Board adapter — posao.hr (`www.posao.hr`, Croatia): a national generalist «for over 20 years», server-rendered behind Cloudflare without a challenge, read on its own list to the page count its title states — **192 pages walked of the 192 «Search results (1/192)» states, 2742 distinct ad ids**; adapter `posao_hr.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.posao.hr, posao.hr -->
<!-- script: posao_hr.py -->
<!-- countries: HR -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1445): `/poslovi/` titled «Search results (1/192)», `/poslovi/stranica/N/` the following pages, 15 cards each, page one also carrying the featured blocks. `posao_hr.py list` (17:40 UTC): 2866 cards over 192 pages, 2742 distinct ad ids — 192 pages walked, the title states 192, equal. No count of ads is stated anywhere. Rules: `/poslovi/*/` (the facets) refused, `/poslovi/stranica/*` re-allowed — the pages are open, the facets never asked. Cards carry title, employer, place, the expiry as written; no contact** · 2026-12-07 -->
<!-- witness: the pages walked against the N the title «(n/N)» states, and the distinct ad ids read — a page count, not an ad count · 2026-12-07 -->
**Shipped 2026-12-07 for #1445.** Measured 17:25–17:40 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, through `_gated` (#1607):

```
GET /poslovi/                   200 — «Search results (1/192)», 270 distinct ids (featured blocks)
GET /poslovi/stranica/16/       200 — the classes in another order («normal_title title»)
posao_hr.py list                2866 cards over 192 pages — 2742 distinct, the title states 192 pages
```

*What it never gives:* an ad count (none is stated), the ad page, contacts.
The sitemap (5 233 addresses on 2026-08-31) is not walked.

## Before the adapter — the country search that found it

**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.posao.hr', '/poslovi/')   open, certain
GET https://www.posao.hr/            200 ×2
GET https://www.posao.hr/poslovi/    200 — «Search results (1/190)», 256 advert ids
```
