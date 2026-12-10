# Board measurement — Malawijob (`www.malawijob.com`, Malawi): «Job Vacancies and Recruitment in Malawi» — **«95 Job ads found» read in a real tab on 2026-12-10 without a visible challenge**; our client gets Cloudflare's «Just a moment...» (403), so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: www.malawijob.com -->
<!-- script: none -->
<!-- countries: MW -->
<!-- content: measured · **a real tab, 2026-12-10: `/` served at 07:26:28 UTC with no challenge shown; its own link to `/job-vacancies-search-malawi` states «95 Job ads found»; page 1 holds 25 adverts, the pager goes to 4, and page 4 (07:28:43 UTC) holds 20, none in common — 3 × 25 + 20 = 95.** The 20 of the last page are dated 29.09.2026; the root's «1118 Open Positions» counts something else · 2026-12-10 -->
<!-- content: indeterminate · **the root answers HTTP 403, 5 536 B, md5 37a9a02e5d8d / c0d9c5104ada — «Just a moment...», a Cloudflare managed challenge — under the declared identity, twice; the rules file could not be read (absence of rules, `certain: False`); nothing of the board was read** · 2026-09-17 -->
<!-- witness: none — nothing was served · 2026-09-17 -->
<!-- route: browser · 95 · 2026-12-10 -->

**Found by the Malawi search of #622 (a country never searched), measured
2026-09-17 16:49–16:52 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #622: one
search naming the national boards and aggregators, no composed host
names; no public employment service found online by that search. *A
measurement, not an adapter.*

```
GET https://www.malawijob.com/   403, 5 536 B, md5 moving ×2 — «Just a moment...»
```

**A challenge** (the `revolico` class): not defeated, not asked of the
user (borne 2); a tab decides whether it is served without a click.
INDÉTERMINÉ; the issue says what blocks.

## The tab of 2026-12-10

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/`, follow its link to `/job-vacancies-search-malawi`, read the
`/job-vacancies-malawi/<slug>-<id>` links, follow the pager (pages 1 to 4, `?page=0` to `?page=3`).

**What to say about the adverts.** The operator posts its own pools: the first advert, from «AFRICAWORK»,
seeks candidates «in anticipation of the future recruitment consulting needs». That is not a vacancy at an
employer. No advert was opened, so closing dates are not known.
