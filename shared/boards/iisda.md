# Board measurement — IISDA (`iisda.government.bg`, Bulgaria): the administrative register that publishes the civil-service competitions — **certificate fixed (2026-12-09); «Общо: 80» read in full in one tab, 80 of 80**; route browser, a recipe, no script

<!-- verified: 2026-12-09 -->

<!-- hosts: iisda.government.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: no-clause · https://iisda.government.bg/legal_information · 2026-12-13 -->
<!-- route: browser · 80 · 2026-12-09 -->
<!-- content: measured · **re-measured 2026-12-09: the certificate is FIXED — rules read (`*`, certain); `/` 200, 18 218 B (19:04:15Z), «Административен регистър», linking `/competitions/competitions_list/all_competitions`; that list 200, 31 060 B (19:05:18Z), «Общо: 80», 10 competitions a page with places («Брой свободни места»), relationship and deadline; no `<a>` pager — its continuation is to be established (#1480)** · 2026-12-09 -->
<!-- content: indeterminate · **`https://iisda.government.bg/`: `URLError [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired` on two reads (06:44 UTC); no rules read (`certain: False`)** · 2026-12-07 -->
<!-- witness: the list's own «Общо: 80» (`#totalCount`), read on page 1 and equal to the 80 distinct ids walked · 2026-12-09 -->

**The route, as measured (2026-12-09):** the WHOLE list in one tab (SEPE recipe, pilot): `/competitions/competitions_list/all_competitions`, a real click on «Следваща» then `click()` on the site's own «Следваща» (1.5 s pause) until it disappears — at most 8 clicks for 80 at 10 a page; 10 → 20 → … → 80 distinct `/competition/<id>`, equal to «Общо: 80»; one row per competition with «Брой свободни места» as a field (HotNigerianJobs rule), past deadlines counted apart; the run line prints «emitted N, site states Общо: N»; no competition opened, nothing loaded outside the tab. The pager is an xajax 0.5 call (`xajax_getItemList`), never called by script (the Lavoro per te class).
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://iisda.government.bg/   SSL: certificate has expired ×2
```

An expired certificate is not bypassed. A control read is due.

## `route: none` withdrawn, the same day

The owner's rule of 18.09.2026 (extended 06.10) classes as non-feasible only a PUBLIC EMPLOYMENT
SERVICE, national or regional, that does not resolve or whose transport fails. This host is not one,
and declaring any other host closed needs the owner's express validation. The dated measure above
stands; the host stays in the feasible denominator as «a measure to redo» until the owner decides.

## What the terms of use say

Read on 2026-12-13 by `bin/fetch-body.py`, in Bulgarian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Правна информация» (legal information), Council of Ministers' administration. Copyright covers the site's software, its design and the information on it «доколкото не съставляват обществена информация» (insofar as it is not public information), and nothing protected may be reproduced without written consent. No robot is named. **The reading applied:** the competitions for civil-service posts that the register publishes are public information, which the clause leaves out.
