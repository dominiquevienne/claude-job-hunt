# Board adapter — Ricebowl (`www.ricebowl.my`, Malaysia): a national board of the AJobThing group — **60 adverts read on 2026-12-20 in 2 list pages of 30, not in date order; off by default, the terms forbid scraping**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.ricebowl.my -->
<!-- script: ricebowl.py -->
<!-- countries: MY -->
<!-- terms-read: forbids-automation · https://www.ricebowl.my/terms-condition · 2026-12-20 -->
<!-- terms: forbids-automation · 2. Use of the Platform · 2026-12-20 -->
<!-- content: measured · **one reading under Q56 by `bin/fetch-body.py`, 2026-12-20 09:04:08–09:04:41Z: `/jobsearch/all-jobs` and `?page=2` gave 60 cards, none in common, from 26 employers, posted 2026-12-11 to 2026-12-20; 4 marked `priority`, 2 on each page; pay on 58 of 60** · 2026-12-20 -->
<!-- content: measured · **`rb_job1.xml` and `rb_job2.xml` hold 67 818 adverts; `/jobsearch/all-jobs` (200, 08:13:07 UTC) states «374,032 jobs results» and gives 30, `?page=2` gives 30 others, none in common** · 2026-12-10 -->
<!-- witness: the sitemap's 67 818 (2026-12-10), which holds the 60 listed; the stated 374 032 is five times more and is not explained · 2026-12-10 -->

**What it is:** A Malaysian board of the AJobThing group, sister of Maukerja (`maukerja.md`). Issue #2172.

**Rules** (`/robots.txt`, 2026-12-20 09:04:08Z): `*` is refused the account and apply paths, `/jobs/`, `/search/*`, the APIs and any `sortBy=`; `/jobsearch/` is open. ClaudeBot is refused `/` by name; Claude-User falls under `*`.

## Refused in writing by the publisher

> «Scrape, crawl, or systematically extract data from the Platform without our prior written consent»

<https://www.ricebowl.my/terms-condition>, section «2. Use of the Platform», under «You must not», read 2026-12-20 by `bin/fetch-body.py` (version «Last Updated: 14 April 2026»; the same sentence as on 2026-12-10). No sum of money and no clause on AI.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.ricebowl.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56):** on a site that forbids robots in writing, a few pages may be read once to write an adapter that ships off. The pilot lifted the host from the pause for it and paused it again after the last request (09:04:41Z). Four requests, all as Claude-User: `robots.txt`, the terms, `/jobsearch/all-jobs` and `?page=2`.

- **The route is the list**, `/jobsearch/all-jobs?page=N`, 30 cards a page. Each card is a `<mkrb-job-card>` element whose attributes carry the whole row: `job-id`, `href`, `job-title`, `company`, `salary`, `job-types` and `locations` (JSON lists), `posted-at` (milliseconds). No advert page is opened.
- **Not in date order.** Promoted cards (`priority="true"`) come first, and the rest is not sorted by day either: page 2 held adverts of 2026-12-11 among those of 2026-12-19. `robots.txt` refuses `sortBy=`. A run reads `--pages` pages (10) and keeps the window; it cannot stop early on age.
- **Pay** is written «MYR2,600 - MYR2,800 Per Month», «Up to MYR1,700 Monthly» (a maximum) or «Undisclosed». Only monthly pay is emitted.
- **Place:** the labels of `locations`, sometimes a postcode («George Town, 10400»). A card placed in «Singapore» is given `SG`.

**Traps:**
- **The stated total is not the number of adverts**: never print it as a count.
- It shares adverts with Maukerja: 10 of 10 home-page ids were the same (2026-12-10). Never sum the two.

**Tests**: `tests/test_ricebowl.py`, offline.

**Never:** an account, a CV or a job-seeker section, a contact.
