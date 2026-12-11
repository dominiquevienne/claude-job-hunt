# Board adapter — dubizzle jobs (`uae.dubizzle.com/jobs/`, United Arab Emirates): shipped as `dubizzle.py` on 2026-12-08 (#789) — **the server-rendered list `/jobs/search/`, page by page through its own `rel=next`, against the «N Ads» it states; the host pages at most 1 000, so `--category` reads one category whole.** The Algolia index the page queries is never called. The measure of 2026-09-20 below is kept as written

<!-- verified: 2026-09-20 -->

<!-- hosts: uae.dubizzle.com -->
<!-- script: dubizzle.py -->
<!-- countries: AE -->
<!-- terms-read: forbids-automation · https://www.dubizzle.com/legalhub/terms/ · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `dubizzle.py jobs` read 40 pages, 1 000 distinct of the 1 359 `/jobs/search/` states — the host's pagination ends at 40 × 25 (02:56:30–02:57:50Z); `--category accounting-finance` read 115 of 115.** Earlier: **`/jobs/` (200, 321 027 / 321 010 B, md5 5ae68986a1ec / e79f1960efee — a rendered element moves) is a Next.js page (`__NEXT_DATA__`) whose Redux state carries the results of the page's own Algolia queries — app id `WD0PTZ13ZS`, index `jobs.com` (the search key is not in `__NEXT_DATA__` — the bundle or a network panel would name it) — including a facet count with `hitsPerPage=0`: `nbHits: 1784`, `required_commitment` FT 1 711, PT 43, CO 24, TP 6 (`exhaustiveNbHits: true`); the list itself (`/jobs/search/`) and the ad were not read; links `/jobs/`, `/ar/jobs/`, `/jobs-wanted/` (job seekers' own ads — not the board); rules read: `*` refused `/report/`, `/profile/*`, `/accounts/*` and nothing under `/jobs/`, no Crawl-delay; `_robots.allowed('uae.dubizzle.com','/jobs/')` → open, certain. Egypt: the prose that named «dubizzle» beside Egypt gave no domain and no source in this search named one — not measured, not composed** · 2026-09-20 -->
<!-- witness: the page's own Algolia `nbHits: 1784` for the index `jobs.com` on 2026-09-20, with its commitment facets summing to 1 784 · 2026-09-20 -->
<!-- terms: forbids-automation · «Restrictions» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Restrictions»:

> «use manual methods or any software, devices, scripts, robots or any other means or processes (including so-called ‘spiders’, ‘bots’ and ‘crawlers’) to scrape the Platform and/or its Content»

<https://www.dubizzle.com/legalhub/terms/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the publisher adds that it «will report any breach of the restrictions listed above to the relevant law enforcement authorities».

**Off by default.** Until the user writes `boards.dubizzle.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `dubizzle.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Named without a domain on the Egypt page's prose and as a bare line on
the Emirates page (#772); the domain established from the search engine's
results (`uae.dubizzle.com/jobs/`, `dubai.dubizzle.com/jobs-wanted/`,
`abudhabi.dubizzle.com/jobs-wanted/`), never composed; measured 2026-09-20 12:33
UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** *A measurement, not an adapter.*

## What it is

dubizzle is the Emirates' classifieds site (the Dubizzle Group, with
Bayut); its jobs vertical lists employers' ads at `/jobs/` and job
seekers' own ads at `/jobs-wanted/` (the latter is not a board). The page
is Next.js; its state carries the Algolia queries the page ran on the
server — the count above is one of them, taken with `hitsPerPage=0` — and
the list page `/jobs/search/` runs the same index with hits.

```
_robots.allowed('uae.dubizzle.com', '/jobs/')   open — /jobs/ not refused, /profile/* and /accounts/* are
GET https://uae.dubizzle.com/jobs/   200 ×2 — __NEXT_DATA__: Algolia jobs.com, nbHits 1784, FT 1711 / PT 43 / CO 24 / TP 6
```

## What an adapter would do, and what it never does

The adapter's first line: the page's own Algolia call (app id and index in
every visitor's page, the search key in the bundle — the shape of
SparkHire's and Cornerstone's tokens, replayed with the page's parameters) on
`/jobs/search/` with hits, paged by `page`, the stated `nbHits` beside the
emitted count; the ad by its page. Never: the seekers' ads
(`/jobs-wanted/`), the contact reveal (a phone behind a button), the
accounts.

## Shipped 2026-12-08 — `dubizzle.py` (#789)

**No Algolia call, no key.** `/jobs/search/` is rendered by the server: «Jobs in UAE • **1,359** Ads», and its `__NEXT_DATA__` carries the 25 hits of the page with `{"page": 0, "totalPages": 40, "hitsPerPage": 25, "totalHits": 1359}`. Each page names the next (`<link rel="next" href="…/?page=2">`); the walk follows it. `/jobs/` itself is a hub (four category links, no list).

**THE HOST PAGES AT MOST 1 000.** `totalPages` is 40 for 1 359 hits: the walk of 2026-12-08 read 40 pages and 1 000 distinct adverts, and the run says «the host pages at most 1000 of the 1359 it states» and exits 6. **`--category <slug>` reads one category whole**: `accounting-finance` stated «115 Ads», 5 pages, 115 read. The declared sitemaps (`/sitemaps/sitemaps/jobs-lpv-en-1.xml`, 1 326 `<loc>`) list category and place pages with a February `lastmod`, never an advert.

**Each hit** gives the title, the employer's «Job Title», «Company Name» (**withheld when the advert sets «Hide Company Name»**; 579 of the 1 000 carry no disclosed employer, hidden or empty), the emirate (Dubai 787, Abu Dhabi 84, Sharjah 72 …), the place, the date, contract, industry, education, experience, remote, and «Monthly Salary» as written («2,000 - 3,999», with its bounds, in **AED** — the field holds no currency, but the same card renders «AED 2,000 - 3,999 per month»). **Gender and nationality preferences are not carried.** No contact is in the hit. The `url` is the advert on its emirate host (`dubai.dubizzle.com`), carried, not fetched.

The rules refuse `/api/`, `/profile/`, `/sitemap-*` and the posting paths to `*`; `/jobs/` is open, `Claude-User` not named. No `Crawl-delay`; 2 s are ours.

