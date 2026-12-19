# Board measurement — Business Advantage PNG (`www.businessadvantagepng.com`, Papua New Guinea): a business magazine whose «Job Listings» are **reposts of PNGJobSeek** — **10 of 10 adverts in its jobs feed on 2026-12-19 carry «ID: <n> on www.pngjobseek.com» and link there** — a board whose terms forbid automated access (§ 2.6, read 2026-12-10), so `pngjobseek.py` is off by default; no adapter here

<!-- verified: 2026-12-19 -->

<!-- hosts: www.businessadvantagepng.com -->
<!-- script: none -->
<!-- countries: PG -->
<!-- terms-read: none-found · https://www.businessadvantagepng.com/privacy-policy/ · 2026-12-19 -->
<!-- content: measured · **`/jobs/feed/` (RSS, 200, 23 351 B, 2026-12-19 12:26:30Z): 10 items, published 2026-11-23 to 2026-12-17; every one ends «To see the full details on this job & to apply: https://pngjobseek.com/jobs/<n>» and «ID: <n> on www.pngjobseek.com» (9 distinct ids; «Finance Manager» 18595 is posted twice). `/jobs/` (200, 89 608 B, 12:25:57Z) shows the same 10, title and «Location:» only, with a page 2** · 2026-12-19 -->
<!-- witness: none — 10 is the number of items in the feed, not a count the site states · 2026-12-19 -->
<!-- route: none · every advert is a repost of PNGJobSeek, with its id and a link to it — nothing of its own to read; and reading PNGJobSeek's adverts here would step around that publisher's written refusal (§ 2.6), which `pngjobseek.py` lets the user cross only by `terms_acknowledged: true` · 2026-12-19 -->

**No terms of use found**, 2026-12-19 at 12:26:08Z: the pages link only a «Privacy policy» (200, read whole), which says nothing of automated access, copying or reuse. *The list `/jobs/` was retrieved at 12:25:57Z, eleven seconds before the terms were read: the order «terms before the list» was not kept, and is said here.*

## What was read, 2026-12-19

`code-europe`, the declared client, `hote-libre` first, four requests:
- `robots.txt` (12:25:54Z): 186 B, Yoast's block, `User-agent: *` and an empty `Disallow:`, `Sitemap: …/sitemap_index.xml`. Open, certain.
- `/jobs/` (12:25:57Z): «Job Listings Archive», ten `<article class="post-item">`, each with a title, «Location:» and an excerpt that names the recruiter («Head Hunters is recruiting … on behalf of a client …»); no date, no employer field.
- `/privacy-policy/` (12:26:08Z), for the terms.
- `/jobs/feed/` (12:26:30Z), which the list page links: RSS with `pubDate`, `link`, and a `content:encoded` that ends with the PNGJobSeek address and id.

**Why no adapter:** the feed would be an easy route (one request, dated), but each of its items is an advert of `pngjobseek.com` under another address. Two reasons follow:
- **Nothing of its own:** a sweep of both boards would propose the same post twice under two keys.
- **A refusal stepped around:** PNGJobSeek's terms forbid automated access (§ 2.6, `pngjobseek.md`), so `pngjobseek.py` is off until the user writes `boards.pngjobseek.terms_acknowledged: true` (#2273). An adapter here would read the same adverts with no such choice. The user who wants them makes that choice on `pngjobseek.py`, where the warning is.

**Found by the coverage order of 27.09** (Papua New Guinea: `pngjobseek.md`, `pngworkforce.md`, `dpm-pg.md`). The search also named single-employer pages (police, education, ICT, foreign affairs, the university), which carry one employer's own posts and are not fiched here.
