# Board adapter — Job Majestic (`www.jobmajestic.com`, Malaysia) — **`jobmajestic.py`: the job list in English, walked page by page as its own pager walks it**; the board's own adverts and the ones it syndicates, the latter marked

<!-- verified: 2026-12-24 -->

<!-- hosts: www.jobmajestic.com -->
<!-- script: jobmajestic.py -->
<!-- countries: MY -->
<!-- terms-read: no-clause · https://www.jobmajestic.com/en/terms-of-use · 2026-12-24 -->
<!-- content: measured · **2026-12-24: `/en/job-vacancy` (200, 11:05:26Z) and `/en/job-vacancy/2` (200, 11:07:10Z), 10 distinct cards each, none shared. On page 1, 7 of the 10 are external (syndicated), on page 2 all 10; each page's pager names the next. No total is stated. Live run 11:18:28Z (`--pages 3`): 30 read, 27 external, contract filled on 30/30** · 2026-12-24 -->
<!-- witness: none — the board states no count; a run says how many pages it read and why it stopped · 2026-12-24 -->

**What it is:** a Malaysian job board, in English, Chinese and Malay. It was attested by the Manatal guide «15 Best Job Posting Sites in Malaysia» (2026-12-23, #2854). Beside its own adverts, **the list carries adverts it syndicates**: `data-is-external="true"`, with a logo linking Hiredly with a utm, read 2026-12-24.

**`jobmajestic.py list [--pages N] [--limit N]`** reads `/en/job-vacancy`, the list the root links, at 10 cards a page, newest first.
- **The pager** is `<div id="job-list-pagination" data-url="/en/job-vacancy">`, with buttons whose `value` is a page number. The page's own script, `job-search-page.bundle.js` (read 2026-12-24 11:06:48Z), asks `GET <data-url>/<n>`, and the browser then shows that address.
- **So the walk is** `/en/job-vacancy`, then `/en/job-vacancy/<n>` for the next value each page's own pager names. It stops when the next button is disabled, when a page brings no new card, or at `--pages` (default 30). The run says which.
- **No address is composed beyond that rule.** The script refuses anything else before it leaves: the terms and privacy pages, `/*/auth/`, `/rf/`, any advert or company page, any query.

**The record:**
- id, address, title, employer, place, `work_mode`, the salary as printed, and `external`.
- **External adverts are emitted, marked `external: true`**, with the board's own `/en/job/e/<id>` address. The third party's link and its utm are never emitted. `ledger_id` is `jobmajestic:<id>` for the board's own adverts, and `jobmajestic:e<id>` for external ones, whose ids come from another range.
- **The place can be a full street address** («(On Site) 47, JALAN …, 52100 Kepong, Kuala Lumpur, Malaysia»). Only the last two parts before the country are kept, with a leading postcode removed; a part that still carries a digit or a street word is dropped. The «(On Site)», «(Remote)» or «(Hybrid)» prefix becomes `work_mode` (pilot, 2026-12-24).
- Cards are deduped by `data-job-id`, since a card can recur on one page.

**The rules** (`robots.txt`, read 2026-12-23 and 2026-12-24 11:04:56Z, 297 B, unchanged): `*` refuses `/en|zh|ms/terms-of-use`, the three privacy pages, `/*/auth/` and `/rf/`, then `Allow: /`. There is no `Sitemap:` and no `Crawl-delay`. The script asks the guard for `claude-user` and sends under that name, at 2 s.

## Terms of use

<https://www.jobmajestic.com/en/terms-of-use>, read 2026-12-24 (PDF printed by the owner from this address on 2026-12-24 and read locally (Q93, Q68); no request was sent). The rules refuse that path to us.

«Terms Of Use», undated. **No clause on robots, spiders, scraping, crawling, automated access or AI use by others.** The «AI-powered matching» section is about the site's own engine. The **Use License** is the stock template: «Permission is granted to temporarily download one copy of the materials … for personal, non-commercial transitory viewing only». It also says you may not «Modify or copy the materials», use them «for any commercial purpose, or for any public display», or «"mirror" the materials on any other server». A candidate's own search, for their own use, is personal and non-commercial (Q85). The adapter never republishes or mirrors. So `no-clause`, **on by default**.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-24, 11:04:56–11:07:10Z: the rules, the root, `/en/job-vacancy`, the pager's script and `/en/job-vacancy/2`. **Run once against the site: `jobmajestic.py list --pages 3`, 2026-12-24 11:18:28–11:18:36Z, exit 0 — 30 jobs on 3 pages (27 external, marked), title, address, employer, place and salary on 30/30, no street kept; stopped by `--pages 3` while the pager named page 4.**

**Ticket:** #2854.

**Never:** the terms or privacy pages, `/*/auth/`, `/rf/`, an account, a CV, the apply, bookmark or share calls (all POSTs), an advert page, a third party's link, a street address.
