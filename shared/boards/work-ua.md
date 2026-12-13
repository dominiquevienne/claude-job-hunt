# Board measurement — work.ua (`www.work.ua`, Ukraine): one of the two largest Ukrainian boards — **a real tab of 2026-12-10 is served its lists without a visible challenge («87 000 вакансій в Україні»)**; our client gets a Cloudflare challenge on the pages, and only the declared sitemap (77332 vacancy ids on 2026-12-08)

<!-- verified: 2026-12-10 -->

<!-- hosts: www.work.ua, work.ua -->
<!-- script: none -->
<!-- countries: UA -->
<!-- terms-read: no-clause · https://www.work.ua/about-us/conditions/ · 2026-12-13 -->
<!-- content: measured · **a real tab, 2026-12-10: 77332 ids were the sitemap's on 2026-12-08; the pages now display. `/jobs/` at 07:23:10 UTC, no challenge shown, title «87 000 вакансій в Україні»; `/jobs-remote/` at 07:25:24 UTC, «4 198 актуальних вакансій», 15 advert ids on page 1 and 15 on page 2 through its own pager (to page 300), none in common.** The tab of 2026-12-08 had met the challenge; whether a clearance kept by the browser explains the difference is not established · 2026-12-10 -->
<!-- content: indeterminate · **re-checked 2026-12-09 (level 6), one read: `https://www.work.ua/` 403, 11 967 B, md5 6aca476d0342, Cloudflare's JavaScript challenge (`_cf_chl_opt`), 21:09:42Z; rules read, `/` and `/jobs/` allowed. No tab (bound 2: the tab of 2026-12-08 met the challenge). The 77332 vacancy ids of the declared sitemaps, read on 2026-12-08, were not re-read: the route is the Q40 question** · 2026-12-09 -->
<!-- content: indeterminate · **77332 distinct vacancies `/jobs/<id>/` listed by the declared `sitemap_index.xml` → `export/google-maps/sitemap_ua_v1…v4.xml` (25 000 + 25 000 + 25 000 + 2 332), read by `bin/fetch-body.py`, 2026-12-08 12:53:02–12:53:34 UTC, 200 each, no challenge; lastmod 2026-11 for 25 330 and 2026-12 for 52 001. A real browser tab got the challenge itself on `/` at 12:52:40Z («Un instant…», 403): bound 2, nothing read there** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.work.ua/` 403 ×2 (11 967 / 11 966 B, md5 moving, `server: cloudflare`), a JavaScript challenge; `/robots.txt` 200 (4 663 B): `ClaudeBot` named with `Crawl-delay: 2` and its own `Allow` list, `Claude-User` not named, `*` open on `/`; `Sitemap: https://www.work.ua/sitemap_index.xml`. A 2026 press overview reports 66 309 new vacancies a week — reported, not measured** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->
<!-- route: browser · 87000 · 2026-12-10 -->

## A tab meets the challenge too (bound 2); the declared sitemap does not

**Read for #1489, 2026-12-08 12:52:40–12:53:34 UTC.**

```
a real browser   /   403 «Un instant…» (the challenge, in the browser's locale),
                     navigate, 1 redirect — stopped there, the tab closed, nothing read
our client       /sitemap_index.xml   200, 31 168 B, 245 children, every lastmod 2026-12-08
                     families (ua + en each): r 56 · e 40 · p 18 · v 4 · ps 2 · pl · main · sitemap_last
                 sitemap_ua_v1.xml    200, 4.35 MB, 25 000 entries, all /jobs/<id>/
                 sitemap_ua_v2…v4     200, 25 000 · 25 000 · 2 332
                 → 77 332 distinct vacancies; lastmod 2026-11 25 330, 2026-12 52 001, one 2013-03
```

- **Bound 1**: the rules are read by our tool. The index and the `v` files are
  open, certain (`*`; `Crawl-delay: 2` named for ClaudeBot is kept by the tool).
- **Bound 2**: the challenge now stands in front of the browser too. Under the
  pilot's rule the tab check stopped at the first sight of it. Nothing was
  solved, clicked or bypassed, and no page was read in the tab.
- **Families not read.** Only the `v` family was opened, and only after its
  first file showed `/jobs/<id>/` addresses. The other families (`r`, `e`,
  `p`, `ps`, `pl`) were not opened. `r` may be résumés, which are never read;
  their nature is not established.
- **What the sitemap gives**: an id, an address and a `lastmod` per vacancy.
  No title, no employer, no place. The advert pages carry those, and they stand
  behind the challenge. **77 332 is the sitemap's enumeration, not a count
  the board states.**
- **Not built (the pilot's decision, 2026-12-08, by precedent: AllJobs #1526).**
  An enumeration with no title, whose adverts stand behind a challenge, is no
  route for a user. The card stays indeterminate and UKR keeps this row «to
  build».

**Not established**: whether the `en` family lists the same ids (not read);
whether the advert pages answer our client (none requested).
**Found by the Ukraine search of #1386 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:55–06:57 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1386; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.work.ua', '/')   open, certain
GET https://www.work.ua/              403 ×2 (Cloudflare challenge)
GET https://www.work.ua/robots.txt    200
```

A tab next — never a solver. The declared sitemap index is unread.

## The tab of 2026-12-10: served without a visible challenge

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/jobs/`, take a list the page links (a category, or `/jobs-remote/`), read the
`/jobs/<id>/` links, follow its own pager. The pager stops at 300, so a large list is not walked whole:
300 × 15 = 4 500 at most. A card marked «Гаряча» (hot) sits among the others. If the tab shows a
challenge, stop: that happened on 2026-12-08.

*The 87 000 is the site's title, not our count.*

## What the terms of use say

Read on 2026-12-13, in a tab (the declared client gets a Cloudflare challenge), in Ukrainian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Правила та умови використання сервісу» (rules and terms of use), Work Ukraine LLC: the user's duties concern what they publish (truthful adverts, one account per employer, no discrimination). No robot, no rule on reading or copying the adverts is named.
