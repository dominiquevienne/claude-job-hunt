# Board adapter — Talent.com Angola (`ao.talent.com`, Angola): the aggregator's Angolan adverts — `talentcom.py --country ao`, **995 in the sitemap on 2026-12-10, 963 emitted, but 725 of them are five work-from-home titles of one employer, «Clubshop | US», 145 rows each**

<!-- verified: 2026-12-10 -->

<!-- hosts: ao.talent.com -->
<!-- script: talentcom.py -->
<!-- countries: AO -->
<!-- content: measured · **`talentcom.py search --country ao`, 2026-12-10 07:20:14–07:53:32Z, exit 6: 1 of the 1 view-pt file read; 995 listed, 995 asked; 963 emitted, 3 gone (404/410), 2 without a readable JobPosting; 0 past their validThrough; 27 with no validThrough and posted more than 60 days ago.** `datePosted` of the 990 dated adverts read: 2024-06-14 to 2026-12-10; `addressCountry` AO on all 963 emitted · 2026-12-10 -->
<!-- witness: the 995 addresses of the `view-pt` sitemap the host's rules declare; the host states no other total that was read · 2026-12-10 -->

**One adapter, one host per country** (#2054): `--country ao` reads the `view-pt` sitemap, where France and
Senegal have `view-fr`.

**The count is not 963 different jobs.** 725 rows are five titles of «Clubshop | US» («Trabalho a partir de
casa (Part-time) – Assistente de Investigação de Mercado Remoto»…), 145 rows for each title, over 110
distinct places in all. 727 rows repeat the
title and employer of another. Each is an advert with its own id, so each is one row and nothing is merged.
The run prints how many rows repeat a title, and the largest employer. **Without them, 238 rows remain.**

**Four rows come from an employer named «TEST ANGOLA»**, with titles such as «PLC Programmer/Designer (TX,
Midland)» placed in Luanda. They are emitted with `employer_says_test: true` and counted. Their place should
not be believed.

**No closing date.** None of the 963 writes `validThrough`, so an advert is emitted only when posted at most
60 days ago (`--max-age N`). Whether it is still open is not established.

**It is an aggregator.** `aggregated_from` is the feed code in the advert's logo address: `clubshop-us` 725,
`jobartis` 78, `energyjobsearch` 51, `manatal-ats` 27. Jobartis has its own card (`jobartis.md`), so some
offers are on both; nothing is merged, because no shared identifier is established.

**Cost:** 2 s between requests, one page per advert, about 34 minutes a run.
