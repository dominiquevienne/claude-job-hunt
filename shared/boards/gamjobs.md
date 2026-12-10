# Board adapter — Gamjobs.com (`gamjobs.com`, Gambia): «Gambia's No. 1 Career & Workforce Solutions Platform», WordPress JobMonster, read on its own list — **29 posts read against the «of 29 jobs» it states, 27 emitted** (2 untitled), tenders marked; adapter `gamjobs.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: gamjobs.com, www.gamjobs.com -->
<!-- script: gamjobs.py -->
<!-- countries: GM -->
<!-- terms-read: personal-use · https://gamjobs.com/terms-of-services/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1552): `/jobs/` and `/jobs/page/2/` list the live `noo_job` posts, 20 a page, and state «Showing 1–20 of 29 jobs»; the job sitemap `wp-sitemap-posts-noo_job-1.xml` lists the same 29 addresses; the REST collection does not expose the type (`/wp-json/wp/v2/noo_job` 404). `gamjobs.py list` (13:24 UTC): 29 cards, 29 distinct post ids, equal; 27 emitted — 2 listed posts have no title at all (`/jobs/38320/`, `/jobs/40287/`) and are named, not emitted. Each card: title, employer, types, places, categories, posting time, closing date; 3 tenders («RFQ:», «RFP;») marked `kind: tender`, and 1 card listed past its own closing date (Chief Mechanic, 03/07/2026) flagged `expired`. No contact on the card. Rules 314 B: only WooCommerce, `add-to-cart`, `/wp-admin/` refused** · 2026-12-07 -->
<!-- witness: the list's own «Showing 1–20 of 29 jobs», printed by `gamjobs.py` beside the distinct post ids — «29 distinct post(s) read, the board states 29 — equal» on 2026-12-07 13:24 UTC; the job sitemap lists the same 29 · 2026-12-07 -->
**Shipped 2026-12-07 for #1552.** Measured 13:19–13:25 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://gamjobs.com/wp-sitemap.xml                    200 — post types post, page, noo_job, noo_resume, noo_company, product
GET https://gamjobs.com/wp-sitemap-posts-noo_job-1.xml    200 — 29 <loc>
GET https://gamjobs.com/wp-json/wp/v2/noo_job             404 — the type is not in the REST API
GET https://gamjobs.com/jobs/                             200 — 20 cards, «Showing 1–20 of 29 jobs», link /jobs/page/2/
gamjobs.py list   29 card(s) over 2 page(s); 29 distinct post id(s), 27 emitted — equal to the 29 stated and the 29 in the sitemap
```

*What it never gives:* résumés (`noo_resume` is in the sitemap and never
read) and the advertisers' contacts. *Tenders are not jobs:* they are
emitted with `kind: tender` so a sweep can leave them out.

## Before the adapter — the country search that found it

**Found by the Gambia search of #1371 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:57–07:59 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1371; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('gamjobs.com', '/')   open, certain
GET https://www.gamjobs.com/          200 ×2 via gamjobs.com — 15 job links
```

## Only what is open is emitted

*(#2168, #2169)* On 2026-12-10, of 32 posts, 24 were emitted; 4 tenders, 2 closed adverts and 2 posts without a title
were counted apart. An advert past its closing date is counted and never emitted; with no closing
date, it stops 60 days after its posting (`--max-age`).
