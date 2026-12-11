# Board measurement — karriere.at (`www.karriere.at`, Austria): «12.700+ freie Stellen»; the list grows by an XHR carrying a CSRF token, so no script; a declared tab SAMPLE of 165 (#2002)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.karriere.at -->
<!-- script: none -->
<!-- route: browser · 165 · 2026-12-09 -->
<!-- countries: AT -->
<!-- terms-read: forbids-automation · https://www.karriere.at/agb-bewerber · 2026-12-10 -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09 16:33–16:34 UTC, `/jobs` rendered with no challenge and no sign-in, 15 adverts; «Weitere Jobs anzeigen» clicked 10 times (the first a real click, then `click()` on the site's own button, 1.5 s pause) — 15 → 30 → … → 165 distinct `/jobs/<id>` out of the «12.700+ freie Stellen» the page states; the site's selection (its default order), never the whole board** · 2026-12-09 -->
<!-- witness: the board's own «12.700+ freie Stellen» in its title · 2026-12-09 -->
<!-- terms: forbids-automation · the terms for applicants · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the terms for applicants:

> «Sämtliche Formen der automatisierten Auswertung unserer Plattform sind verboten.»

In English: every form of automated evaluation of our platform is forbidden.

<https://www.karriere.at/agb-bewerber>, read 2026-12-10.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the
user writes `boards.karriere-at.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j),
`checked_run.py tab karriere-at` answers «off»: no tab is opened on it, and the scan report names it as not read, with the
clause. With the line it is read as before, in the user's name. The refusal stands either way (#2315).

**What it is:** an Austrian job board, named in search results and listed on the government's page
of general job boards (`oesterreich.gv.at`).

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path in a separate step: `*` group, ClaudeBot and Claude-User both allowed. `/` returned 200,
101 241 B, at 16:30:06Z, and `/jobs` returned 200, 222 670 B, at 16:30:26Z: «Jobs - Stellenangebote -
Arbeit | 12.700+ freie Stellen | karriere.at». It shows **15 adverts `/jobs/<id>`** server-rendered.
There is no pager link and no challenge.

**Why it is not a script.** The page's scripts were read in read-only mode with the guard taken, and
nothing was sent. «Weitere Jobs anzeigen» calls `ev()` in `controller/jobsSearch.js`, which builds
`/jobs` plus `page=N` (`e.page>1&&(l.page=e.page)` in `es()`) and sends it through `L.HI`, module
40423 of `4365.js`. That client attaches **`"X-CSRF-TOKEN":(0,o.Q)()`** and `X-Requested-With:
XMLHttpRequest` to every request. A token, so the stop rule of 08.12 applies. **`/jobs?page=N` is never
loaded outside the tab**: it is an address built for a tokened XHR, not one the page writes for
navigation.

**The tab sample (recipe validated by the pilot, 2026-12-09):** one real tab, `navigate` to `/jobs`
(bound 0: the list renders without a click). Then **10 clicks, no more**, on «15 weitere Jobs laden» /
«Weitere Jobs anzeigen». The first was a real click, the next 9 `click()` on the site's own button,
with a 1.5 s pause and a wait for the advert count to rise. Count read after each: 15, 30, 45, 60, 75,
90, 105, 120, 135, 150, 165. **Every advert link carries `target=_blank` (165 of 165), and none was
clicked.**

**Sample 165 of 12 700+, the site's selection, not the board.**

**Never:** an advert link (they open new tabs), sign-in, `/lp/lebenslauf-anlegen` or other CV pages,
`/jobs?page=N` by URL.
