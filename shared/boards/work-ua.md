# Board measurement — work.ua (`www.work.ua`, Ukraine): one of the two largest Ukrainian boards — **the pages stand behind a Cloudflare challenge for our client AND for a real browser tab (bound 2); its declared vacancy sitemap is served to our client and lists 77332 vacancies `/jobs/<id>/`**; no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: www.work.ua, work.ua -->
<!-- script: none -->
<!-- countries: UA -->
<!-- content: indeterminate · **re-checked 2026-12-09 (level 6), one read: `https://www.work.ua/` 403, 11 967 B, md5 6aca476d0342, Cloudflare's JavaScript challenge (`_cf_chl_opt`), 21:09:42Z; rules read, `/` and `/jobs/` allowed. No tab (bound 2: the tab of 2026-12-08 met the challenge). The 77332 vacancy ids of the declared sitemaps, read on 2026-12-08, were not re-read: the route is the Q40 question** · 2026-12-09 -->
<!-- content: indeterminate · **77332 distinct vacancies `/jobs/<id>/` listed by the declared `sitemap_index.xml` → `export/google-maps/sitemap_ua_v1…v4.xml` (25 000 + 25 000 + 25 000 + 2 332), read by `bin/fetch-body.py`, 2026-12-08 12:53:02–12:53:34 UTC, 200 each, no challenge; lastmod 2026-11 for 25 330 and 2026-12 for 52 001. A real browser tab got the challenge itself on `/` at 12:52:40Z («Un instant…», 403): bound 2, nothing read there** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.work.ua/` 403 ×2 (11 967 / 11 966 B, md5 moving, `server: cloudflare`), a JavaScript challenge; `/robots.txt` 200 (4 663 B): `ClaudeBot` named with `Crawl-delay: 2` and its own `Allow` list, `Claude-User` not named, `*` open on `/`; `Sitemap: https://www.work.ua/sitemap_index.xml`. A 2026 press overview reports 66 309 new vacancies a week — reported, not measured** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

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
