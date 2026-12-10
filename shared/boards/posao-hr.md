# Board adapter — posao.hr (`www.posao.hr`, Croatia): a national generalist «for over 20 years», server-rendered behind Cloudflare without a challenge, read on its own list to the page count its title states — **192 pages walked of the 192 «Search results (1/192)» states, 2742 distinct ad ids**; adapter `posao_hr.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.posao.hr, posao.hr -->
<!-- script: posao_hr.py -->
<!-- countries: HR -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1445): `/poslovi/` titled «Search results (1/192)», `/poslovi/stranica/N/` the following pages, 15 cards each, page one also carrying the featured blocks. `posao_hr.py list` (17:40 UTC): 2866 cards over 192 pages, 2742 distinct ad ids — 192 pages walked, the title states 192, equal. No count of ads is stated anywhere. Rules: `/poslovi/*/` (the facets) refused, `/poslovi/stranica/*` re-allowed — the pages are open, the facets never asked. Cards carry title, employer, place, the expiry as written; no contact** · 2026-12-07 -->
<!-- witness: the pages walked against the N the title «(n/N)» states, and the distinct ad ids read — a page count, not an ad count · 2026-12-07 -->
<!-- terms: forbids-automation · article 10 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 10:

> «All users (registered or unregistered) are prohibited from using automated means of data processing (so-called data or web scraping, which includes any data extraction system, such as spiders, robots, harvesting bots, crawlers and others) without the prior written approval of the Company for: (i) collecting any user job advertisements from the Website»

<https://www.posao.hr/terms-of-use/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The same text sets a contractual penalty of 5 000 EUR.

**Off by default.** Until the user writes `boards.posao-hr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `posao_hr.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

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
