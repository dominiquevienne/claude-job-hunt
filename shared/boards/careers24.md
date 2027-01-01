# Board adapter — Careers24 (`www.careers24.com`, South Africa; Botswana, Lesotho and Namibia through its own location filter): a generalist board — **«4857 South Africa Jobs» on 2026-12-21, «3 Botswana Jobs», «2 Lesotho Jobs» and «9 Namibia Jobs» with remote jobs excluded on 2026-12-23**; the transport refuses our client with a Cloudflare 403, and a tab is served the list with no challenge: `route: browser` (#2625, #2813, #2817)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.careers24.com -->
<!-- script: none -->
<!-- countries: ZA BW LS NA -->
<!-- terms-read: no-clause · https://www.careers24.com/terms/ · 2026-12-21 -->
<!-- content: measured · **a tab, 2026-12-21 01:53Z, was served `/` and `/jobs/` with no visible challenge, while `fetch-body.py` under Claude-User got HTTP 403, Cloudflare «Attention Required!», 4 574 B on `/` at 01:47:5xZ.** `/jobs/` states **«4857 South Africa Jobs»**, 10 cards a page under `/jobs/adverts/<id>-<slug>/`; each card gives title, place, «Job Type», «Posted» and «N Days left». The pager's links are `#`: page 2 came from `POST /Search/_SearchResults` (200) with the address unchanged **Botswana (#2813), a tab, 2026-12-23 ~15:45Z, no visible challenge: the list's own location filter (Botswana, then «Exclude Remote Jobs», each applied by «APPLY FILTERS») navigates by GET to `/jobs/lc-botswana/rmt-excl/`, which states «3 Botswana Jobs»; 3 distinct adverts, all placed «Botswana», posted 07 to 14 Dec 2026, 3 to 52 days left. With remote jobs included the same filter states 107, of which «Show Remote Jobs Only (104)» — mostly South African remote work, not Botswana.** **Lesotho and Namibia (#2817), a fresh tab, 2026-12-23 ~15:55Z, no visible challenge, the same filter: `/jobs/lc-lesotho/rmt-excl/` states «2 Lesotho Jobs», 2 read; `/jobs/lc-namibia/rmt-excl/` states «9 Namibia Jobs», 9 read.** · 2026-12-23 -->
<!-- witness: the list's own «4857 South Africa Jobs», read in a tab — a statement of the board, not our count · 2026-12-21 -->
<!-- route: browser · 4857 · 2026-12-21 -->
<!-- counts: ZA 4857 (2026-12-21) · BW 3 · LS 2 · NA 9 · 2026-12-23 -->

**What it is:** one of South Africa's large generalist boards; recruiters and agencies post through
`recruiter.careers24.com`. Named in #1976 (CareerJunction), where the reading stopped at the 403; found again by the national
pass on Eswatini (#1385), where its city index showed South African cities only. Issue #2625.

## The rules, the refusal, the terms and the name we send

- **Rules** (`robots.txt`, 200, 646 B, 20 lines, 2026-12-21 01:47:45Z): **one group** of 19 `User-agent` lines, 18 distinct agents — Scrapy (twice),
  SimplePie, Yandex, moget, ichiro, NaverBot, Yeti, Baiduspider, Baiduspider-video, Baiduspider-image, sogou spider,
  YoudaoBot, Twitterbot, SemrushBot, PetalBot, Sogou web spider, GrapeshotCrawler, ias-or — with `Disallow: /`.
  **There is no `*` group, and neither `ClaudeBot` nor `Claude-User` is named**, so nothing is refused to us
  (`_robots.allowed`: True and certain on `/`, `/jobs/`, `/terms/`).
- **The transport refuses our client**: `/` answers 403, Cloudflare «Attention Required!» (4 574 B, cf-ray …-ZRH). Under
  Q40 a refusal served to our client does not close the tab; the tab (01:48Z and 01:53Z) showed no challenge. Nothing was
  clicked through; the one click was the list's own page «2».
- **Terms** (`/terms/`, «Jobseeker Terms of Service and Privacy Policy», read in the tab): accounts, the CV database and
  personal information; no clause on automated access, robots, scraping, copying or AI. So: `no-clause`.

## The route

`/jobs/` in a tab: 10 cards a page, the pager driven by `POST /Search/_SearchResults`. No HTTP script is written while the
client gets the 403: replaying that POST from our client (Q60) would meet the same refusal. The card is reopened for a
script if `/` stops refusing our client.

## Botswana (#2813, 2026-12-23)

Found by the coverage pass on Botswana: a web search returned a Gaborone advert on Careers24. The site's list page carries a
location filter whose top level lists South Africa «(4641)», then Botswana, Eswatini, Lesotho, Namibia and Zimbabwe without
counts. Botswana, Lesotho and Namibia are measured (#2813, #2817); Eswatini and Zimbabwe are not declared.

**The recipe, in a tab** (terms read first in the same tab, `/terms/`, unchanged: `no-clause`):

1. Open `https://www.careers24.com/jobs/`. A visible challenge → stop, click nothing (Q40).
2. In «Refine your search», Location → **Botswana**; Remote Jobs → **Exclude Remote Jobs**; **APPLY FILTERS**. The page
   navigates by GET (Q88: a filter with no side effect is a read) to `/jobs/lc-botswana/rmt-excl/`.
3. Read the stated «N Botswana Jobs» and the cards under `/jobs/adverts/<id>-<slug>/`: title, place, «Job Type»,
   «Posted», «N Days left». A card with no days left is counted and not kept.

**Remote jobs are excluded on purpose**: with them included, the same filter states 107, of which 104 are remote jobs the
site files under every location, mostly in South Africa. They are not Botswana's market.

On 2026-12-23: **3 stated, 3 read** — Contracts Manager | Africa Operations (posted 14 Dec, 52 days left), Fund Accountant
(11 Dec, 3 days left), Quality Manager (07 Dec, 45 days left), all «Permanent», all placed «Botswana».

## Lesotho and Namibia (#2817, 2026-12-23)

The same recipe as Botswana, with **Lesotho** or **Namibia** as the location (a fresh tab; `/terms/` read first, unchanged).
One step differs from what a reader might expect: a script that only sets the location radio is ignored by the page; the
radio has to be clicked, as a person would, before «APPLY FILTERS».

- **Lesotho** (`/jobs/lc-lesotho/rmt-excl/`): **«2 Lesotho Jobs», 2 read**, both «Permanent», placed «Lesotho», posted 30 Nov
  and 11 Dec 2026, 38 and 9 days left. **One is titled «SS_Test Executive Head: Brand»** — by its title a test posting the
  site left online; it is counted as served and said here, not judged further.
- **Namibia** (`/jobs/lc-namibia/rmt-excl/`): **«9 Namibia Jobs», 9 read**, all «Permanent», placed «Namibia», posted 06 Nov to
  21 Dec 2026, 6 to 49 days left (sales, retail store managers, warehouse, a fitness instructor, a branch manager).

