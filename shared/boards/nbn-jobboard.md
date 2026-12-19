# Board adapter — Nefesh B'Nefesh Job Board (`www.nbn.org.il/jobboard/`, Israel): English-language jobs across Israel — **310 open jobs from 155 employers on 2026-12-19, read from the board's own job feed by `nbn_jobboard.py`, which opens no job page**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.nbn.org.il -->
<!-- script: nbn_jobboard.py -->
<!-- countries: IL -->
<!-- terms-read: no-clause · https://www.nbn.org.il/privacy-policy/ · 2026-12-19 -->
<!-- content: measured · **`nbn_jobboard.py list`, 2026-12-19 13:50:13–13:51:18 UTC, exit 0, 33 requests: 32 feed pages, 319 jobs, page 33 empty (the end of the feed); 8 older than 60 days, 1 published with an empty title; 310 emitted, published 2026-10-21 to 12-17, from 155 employers (Jerusalem 77, Tel Aviv 63, 47 without a place)** · 2026-12-19 -->
<!-- witness: none — the board's page says «Over 1,000 jobs from over 280 companies»; its feed held 319 on 2026-12-19, and the difference is not explained here · 2026-12-19 -->

**Terms read**, 2026-12-19 at 13:46:05Z: the site's footer links «Legal disclaimer» and «Privacy policy», and both lead to the same text, read whole. It is about personal data (rights, retention, processors). Its «automated means» and «automated decision-making» are the GDPR's, about the site's processing of a person's data; nothing on reading the site. **The order was not kept:** `/jobboard/`, which shows six jobs, was retrieved at 13:40:42Z, before the terms. It is said here.

**The rules:** `robots.txt` (13:40:41Z) refuses to `*` only old news archives (`/news/`, `/archive/`…). It names `ClaudeBot`, `GPTBot`, `PerplexityBot` and others with `Allow: /`.

## The adapter

**The route (#2502)** is WP Job Manager's own feed: `/jobboard/?feed=job_feed`, then `&paged=N`, ten jobs a page, newest first.
- **What each `<item>` carries:** the title, `/jobboard/job/<slug>/`, `pubDate`, and the plugin's `job_listing:company`, `job_listing:location` and `job_listing:job_type` (any may be absent).
- **What is never emitted:** the description, which the feed also carries.
- **The key** is the slug.

**The walk stops** at a page with no item (the end of the feed, page 33 on 2026-12-19), at the first page where every job is older than `--max-age`, or after `--pages` (40).
- The feed states no closing date. A job is set aside once older than `--max-age`.
- A job published with an empty title (`/jobboard/job/100040436/`) is counted apart. The first run had counted it as a misreading, and every run would have ended partial.

**Not read:** the Civil Service Commission's tender system. The search named `ejobs.gov.il/gius` from an old notice; its `robots.txt` timed out (13:4xZ), a missed reading. It was not asked again, and nothing about it is declared.

**Found by the coverage order of 27.09** (Israel, besides Drushim and Jobnet; also `alljobs.md`, `jobmaster.md`, `taasuka.md`). The search also named Mploy, Janglo and Secret Tel Aviv without an address. A hostname is not composed from memory (#1374), so they wait for a search that gives one.
