# Board adapter — Boss.az (`boss.az`, Azerbaijan): the first national board — shipped as `bossaz.py`, **the 129 category pages its server renders, merged: 477 of the 528 its search states**; four categories render fewer than their own total

<!-- verified: 2026-12-08 -->

<!-- hosts: boss.az -->
<!-- script: bossaz.py -->
<!-- countries: AZ -->
<!-- terms-read: forbids-automation · https://boss.az/pages/terms-conditions · 2026-12-10 -->
<!-- content: measured · **`bossaz.py list` on 2026-12-08 19:02–19:08 UTC: 477 distinct vacancies from the unfiltered search and 129 category pages** — title, employer and place on all 477, pay on 441; 4 categories (248, 52, 86, 268) render 51 fewer than their own totals, never paged — the run says so and exits 6 (`EXIT_PARTIAL`) after emitting · 2026-12-08 -->
<!-- witness: the unfiltered search's `totalCount` (528) against the 477 read — the 51 missing are exactly the 51 the four categories do not render, so the categories partition the total · 2026-12-08 -->
<!-- terms: forbids-automation · § 8.3 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 8.3:

> «avtomatik proqramlarla giriş əldə etmək»

In English: gaining access with automatic programs is forbidden.

<https://boss.az/pages/terms-conditions>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the sentence stands in the section on software, which also covers the domain name and the site (§ 8.1); the doubt is read prudently.

**Off by default.** Until the user writes `boards.bossaz.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `bossaz.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**The second of Azerbaijan's order of market (the pilot's queue of 2026-12-08; the
country had HelloJob), measured 2026-12-08 18:59–19:08 UTC; issue #1817.** The data's
address was read in the page's flight data before any tab; no tab was opened.

```
rules        /robots.txt                          `*` Allow /, /search/*, /vacancies/*; Disallow /admin, /login,
                                                  /signup, /profile, /bookmarks
the search   /search/vacancies                    Next.js App Router; self.__next_f carries the Apollo cache
                                                  preloadedAds.vacancies = {totalCount: 528, nodes: [24], pageInfo}
the rest     a GraphQL client                     whose address none of the 11 loaded chunks names — not sought further
the walk     /vacancies → 129 × /search/vacancies?categoryIds=N, each page's own connection (110: 15 of 15)
```

## What is never emitted

Each vacancy node carries `jobDescription`, `requirements`, `email` and `phones`:
none of them leaves. No vacancy page is opened.
