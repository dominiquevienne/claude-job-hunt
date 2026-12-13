# Board measurement — Jobs.bg (`www.jobs.bg`, Bulgaria): the market leader — **the declared client gets a Cloudflare challenge (403 «Just a moment...»); a real browser tab is served the list `/front_job_search.php` directly: «23852 Обяви за работа», 20 adverts a scroll**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.jobs.bg, jobs.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: personal-use · https://www.jobs.bg/terms.php · 2026-12-13 -->
<!-- content: measured · **«23852 Обяви за работа» stated by `https://www.jobs.bg/front_job_search.php` (its title; the root says «Търсене в 23 852 обяви», «Днес: 885») in a real browser tab, 12:39:40–12:40:30 UTC — both documents answered 200 themselves (`navigate`, 0 redirect, no reload), no interstitial and no widget; 20 adverts `/job/<id>`, 20 more on each scroll** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.jobs.bg/` 403 ×2 (5 468 / 5 469 B, md5 moving, `server: cloudflare`), «Just a moment...»; `/robots.txt` 403 (5 508 B), rules unread, `certain: False` — the same as the country page recorded** · 2026-12-07 -->
<!-- witness: the list's own «23852 Обяви за работа» · 2026-12-08 -->
<!-- route: browser · 23852 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the list directly

**Read for #1481, 2026-12-08 12:39:40–12:40:30 UTC, one tab.**

```
a real browser   /                       200 (navigate, 0 redirect, history 2)
                                         «Търсене в 23 852 обяви» · «Днес: 885»
                 /front_job_search.php   200 (navigate, 0 redirect, history 3)
                                         title «JOBS.BG - 23852 Обяви за работа»
                                         no interstitial, no widget
                                         20 adverts /job/<id>
                 one scroll              the page itself calls
                                         front_job_search.php?ajax=1&page=2
                                           &last_list_datetime=…&last_job_type_order=…
                                         → 40 adverts
                 /robots.txt (fetch from the page)   403, 770 B — unread
```

- **Bound 1**: the rules could not be read, either by our client (403, 2026-12-07)
  or from the tab (403, 770 B). Since #283 a missed read is an absence of rules:
  `allowed('www.jobs.bg', '/front_job_search.php')` answers open,
  `certain: False` (12:40:12Z). If the rules are ever read, they are re-applied
  to the list and to `?ajax=1&page=N`.
- **Bound 2**: the challenge stands in front of the CLIENT. The tab was served
  at once, with no reload. Nothing was solved, clicked or bypassed. **A tab
  that ever shows the challenge is recorded as such, and the sweep stops
  there.**

### The recipe a sweep follows

1. Open `https://www.jobs.bg/front_job_search.php` in the user's browser (take
   the guard on that exact path first). **If the page shows «Just a moment...»
   or a checkbox, stop: `checked_run.py browser jobs-bg --antibot`.**
2. Read the count in the title, «<n> Обяви за работа». `<n>` is the witness.
3. Each advert is a link `/job/<id>`. Read the title, the employer, the place
   and the date from the card. Scroll: the page loads 20 more through its own
   `?ajax=1&page=N` call.
4. **By default a sweep is a DECLARED SAMPLE**: the first pages of the
   unfiltered list (the most recent adverts), at a steady pace, with the count
   read and the count stated both said. 23 852 adverts at 20 a scroll is about
   1 190 scrolls. That is volume, not a refusal, so the full walk stays
   available, **but only as an explicit option**. **The total is never rebuilt
   by walking the site's categories one after the other**: categories overlap,
   and a sum of them is not the board (the pilot's decision, 2026-12-08).
   Pass the distinct adverts read as `--listed` and `<n>` as `--witness`. A
   partial walk says it is a sample.

**Not established**: whether the page's `ajax=1` call answers our declared
client (not asked), and what an advert page adds (none was opened).
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://www.jobs.bg/             403 ×2 «Just a moment...»
GET https://www.jobs.bg/robots.txt   403
```

A tab next — never a solver.

## What the terms of use say

Read on 2026-12-13, in a tab (the declared client gets a Cloudflare challenge on the home page), in Bulgarian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Условия за ползване» (terms of use), § 3.3: the user may not use, copy, modify or distribute content that is not theirs «за цели, различни от или несъвместими с ползването на Услугите и с предназначението на Сайта» (for purposes other than, or incompatible with, the use of the Services and the site's purpose) without prior written consent. No robot is named. **The reading applied:** a clause on copying that names no robot is read at its narrowest; one person reading adverts to look for a job uses the site for its purpose.
