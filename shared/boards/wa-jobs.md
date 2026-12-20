# Board adapter — WA Government Jobs (`search.jobs.wa.gov.au`, Australia): the job search of Western Australia's public sector — **583 jobs stated on 2026-12-20, 20 a page; off by default, the WA Government's terms forbid automation and AI**

<!-- verified: 2026-12-20 -->

<!-- hosts: search.jobs.wa.gov.au, jobs.wa.gov.au -->
<!-- script: wa_jobs.py -->
<!-- countries: AU -->
<!-- terms-read: forbids-automation · https://www.wa.gov.au/terms-of-use · 2026-12-20 -->
<!-- terms: forbids-automation · Using the WA.gov.au website in the right way · 2026-12-20 -->
<!-- content: measured · **one reading under Q56 by `bin/fetch-body.py`, 2026-12-20 10:37–10:39Z: `/jobs/search` states «Displaying 1 - 20 of 583 in total» (30 pages); its 20 cards all read, from 15 agencies, a salary band on 20, closing between 2026-12-23 and 2027-02-28; the sitemap lists 583 `/jobs/` addresses** · 2026-12-20 -->
<!-- witness: «Displaying 1 - 20 of N in total» on the first page; a pass reads to it · 2026-12-20 -->

**What it is:** the WA Jobs and Workforce Hub (`jobs.wa.gov.au`) is the Western Australian Government's job hub, named by a search on 2026-12-20. Its job search runs on `search.jobs.wa.gov.au` («WA Government Jobs»), linked from the hub's root. The departments, the health services and the schools post on it. Added by issue #2555.

**Rules** (read 2026-12-20 as Claude-User):
- `jobs.wa.gov.au/robots.txt` (Drupal, 10:37:23Z) refuses `/search/`, `/search?` and Drupal's own paths.
- `search.jobs.wa.gov.au/robots.txt` (10:37:50Z) refuses `bedrockbot` everything. To `*` it refuses `/v1/candidate_details`, `/me/`, `/api/`, `/pages/*/blocks/`, `/jobs/search?query=` and `/jobs/search?*&query=`, and sets **`Crawl-delay: 5`**. `/jobs/search` and `/jobs/search?page=N` are allowed (`allowed()`, certain).

## Refused in writing by the publisher

> «no automation: not access or use the WA.gov.au website or Other Government Services using automated means (whether or not including the use of bots or artificial intelligence)»

<https://www.wa.gov.au/terms-of-use>, the terms linked from the hub's root, section «Using the WA.gov.au website in the right way», read 2026-12-20 10:37:44Z by `bin/fetch-body.py`. «Other Government Services» are the services of other WA Government departments and agencies that the site links to, which covers the job search. The same terms also forbid using «any software (like bots, scraper tools etc) to access, monitor or copy» them, under «monitoring or copying». No sum of money is named; the clause names AI.

**Off by default** (owner, 2026-12-10, Q46; 2026-12-11, Q48). A tab that Claude drives is automation too. Until the user writes `boards.wa-jobs.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56):** on a site that forbids automation in writing, a few pages may be read once to write an adapter that ships off. Eight requests, all as Claude-User: both `robots.txt`, the hub's root, `www.wa.gov.au/robots.txt` and the terms, the search's root, its sitemap, and `/jobs/search`. **No run has been made**: the list was read once.

- **The route is the list without a query** (`_careerpages.py`, shared with Tasmania's `tas-jobs.md`), `/jobs/search?page=N`, 20 jobs a page, the pager counting from 1 (30 pages on 2026-12-20). The header states the count, and a pass reads to it. `Crawl-delay: 5` binds: a full pass is about 30 requests, 5 s apart.
- **`--query` is never sent**: the rules refuse `/jobs/search?query=`. It keeps the jobs whose title, department or occupation carry its words.
- **No posted day.** A card carries only its closing time («Closing at: Jan 1 2027 - 16:00 AWST»), so a job is set aside only when that day has passed.
- **The record:** title, department, employment type(s) (a card can list several), level, branch, place, occupation, closing day. **Pay** is the site's salary band («From $90,000», «Over $160,000»), and only its floor is emitted (`salary_min`, never a maximum). That was on 20 of the 20 cards read.
- **The id is the slug** of `/jobs/<slug>`. Some slugs end with a UUID, others do not. No job page is opened.

**Tests**: `tests/test_wa_jobs.py`, offline.
