# Board measurement — DEV.bg (`dev.bg`, Bulgaria): the IT community's job board — **the declared client gets 429 on the very first request, a day apart; a real browser tab is served the category lists directly — «305 backend обяви за работа (88 нови)», 20 adverts a page, a FacetWP pager**: a browser route, by category

<!-- verified: 2026-12-08 -->

<!-- hosts: dev.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: personal-use · https://dev.bg/terms/ · 2026-12-19 -->
<!-- content: measured · **305 adverts stated by the category `https://dev.bg/company/jobs/back-end-development/` in its title, «305 backend обяви за работа (88 нови)», in a real browser tab, 12:43:50–12:44:30 UTC (the body says «306 обяви» beside it) — the document answered 200 itself (`navigate`, 0 redirect), no interstitial and no widget; 20 adverts `/company/jobads/<slug>/`, a FacetWP pager of 16 pages. No country-wide total was read: `/jobs/` and `/company/jobs/` redirect to the root. The declared client still gets 429 on its FIRST request at 12:43:13Z (267 B, no `Retry-After`)** · 2026-12-08 -->
<!-- content: indeterminate · **`https://dev.bg/` 429 ×2 (267 B, md5 9cd5b0b89ecb identical, `server: cloudflare`), «429 Too Many Requests — The user has sent too many requests in a given amount of time», on the first request of the session; `/robots.txt` 200 (124 B), `*` open on `/`** · 2026-12-07 -->
<!-- witness: each category's own title, «<n> <field> обяви за работа» — 305 for back-end · 2026-12-08 -->
<!-- route: browser · 305 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the category lists directly

**Read for #1484, 2026-12-08 12:43–12:44 UTC, one tab.**

```
our declared client  /                        429, 267 B, first request of the day (12:43:13Z)
                                              — a standing refusal, not a rate we exceeded
a real browser       /                        200 (navigate, 0 redirect), «DEV.BG – Job board за IT обяви»
                     /jobs/, /company/jobs/   both redirect to /  — the root is the hub
                     /company/jobs/back-end-development/
                                              200 (navigate, 0 redirect), no interstitial, no widget
                                              title «305 backend обяви за работа (88 нови)»
                                              body «306 обяви» — the two counts differ by one
                                              20 adverts /company/jobads/<slug>/
                                              pager: FacetWP, <a class="facetwp-page" data-page="N">, 16 pages
```

- **Bound 1**: the rules (124 B) are read by our tool and open, certain, on
  `/`, `/jobs/`, `/company/jobs/` and the category path.
- **Bound 2**: the 429 stands in front of the CLIENT. The tab was served at
  once. Nothing was solved, clicked or bypassed. **A tab that ever shows a
  challenge or a 429 is recorded as such, and the sweep stops there.**

**The count is per category, never national.** The root lists the categories
(`/company/jobs/<field>/`: back-end, java, python, .net, c, go, node-js…) and
the cities (`/sofia/`, `/varna/`, `/ruse/`, `/burgas/`, `/plovdiv/`,
`/remote/`). An advert can sit in several categories, so the categories' counts
do not add up to a total. The route figure on this card is the one category
measured (305 for back-end), not the board.

### The recipe a sweep follows

1. Open a category `https://dev.bg/company/jobs/<field>/` the root links (take
   the guard on that exact path first). **If the page shows a challenge, a
   checkbox or «429», stop: `checked_run.py browser dev-bg --antibot`.**
2. Read the title's «<n> … обяви за работа». `<n>` is that category's witness.
3. Each advert is a link `/company/jobads/<slug>/`. Read the title, the employer
   and the place from the card. Page with the FacetWP pager's own buttons
   (`data-page`). **The address a page change produces was not read on
   2026-12-08. Never compose it.**
4. Deduplicate across categories by the advert's slug. Pass the distinct
   adverts read as `--listed`, and the categories' witnesses as such, never
   summed.

**Not established**: why the title and the body differ by one (305 / 306), and
what an advert page adds (none was opened).
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('dev.bg', '/')   open, certain
GET https://dev.bg/              429 ×2 «Too Many Requests»
```

A 429 on a first request is a limit aimed at the client class; a slower
control read is the next measure.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: `https://dev.bg/terms/` answered 429 to our client (Cloudflare, 10:18:11 UTC); not retried. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

`bin/fetch-body.py` got HTTP 429 (08:35:54Z); read in a tab, which showed no challenge («Общи Условия», last updated 17.08.2026). Point 2.6: «Никой няма право да използва по какъвто и да е начин, да копира, модифицира или разпространявате съдържание от Сайта за цели, различни от или несъвместими с ползването на Услугите и с предназначението на Сайта, без изричното предварително писмено съгласие на DEV.BG.» — no use, copy or distribution of the content for purposes other than, or incompatible with, the services and the site's purpose. **Nothing names robots, scraping or automated means** (every «автоматичн…» in the text is about the site's own processing), nothing about AI, no sum.
