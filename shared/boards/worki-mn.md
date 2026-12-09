# Board adapter — Worki (`worki.mn`, Mongolia): a national job board on Nuxt, its list behind its own GraphQL `jobFilter` query — `worki_mn.py list`, **the allow-list only; never the description, the requirements or a CV**

<!-- verified: 2026-12-09 -->

<!-- hosts: worki.mn, graphql.worki.mn, api.worki.mn -->
<!-- script: worki_mn.py -->
<!-- countries: MN -->
<!-- route: http -->
<!-- content: measured · **`worki_mn.py list` on 2026-12-09 09:19:27–09:19:32 UTC: 3 pages, 43 distinct ads against the 43 `totalElements` states — equal; title, employer, position type, level, places and expiry on 43 of 43, a salary figure on 24, «negotiable» on 19; places: Улаанбаатар on 43; FULL_TIME 41, SHIFT 2** — the whole list on the day · 2026-12-09 -->
<!-- witness: page 1's `totalElements`, printed beside the ads read — never this run's denominator · 2026-12-09 -->

**Mongolia's fourth adapter, for the country's level 3. Measured 2026-12-09 09:15–09:19 UTC;
issue #1908.** Named by its own App Store listing («Worki.mn»). Not the Slovak Worki
(`worki.md`, `www.worki.sk`). The public service's eJob platform has no address we could
read: see `ejob-mn.md`.

**The rules.** `worki.mn/robots.txt` (200, 1 248 B) holds only Cloudflare's «content signals»
comments, with no group; `graphql.worki.mn/robots.txt` answers 400, which counts as an absence
of rules (`certain: False`, #283).

**The address, from the client bundle** (`/_nuxt/34f01c0.js`). The store's `filterJobs` POSTs
`jobFilter` to `https://graphql.worki.mn/graphql`. Every one of the site's own calls passes
`searchType: "ALL"`. Without it the resolver answers 500, and so does `GET
api.worki.mn/api/job`, the bundle's `getAll`; both were measured once and never retried.
The router declares `/job/:id`: `https://worki.mn/job/85141927133773` answered 200, titled
by its ad.

**The record — an allow-list:** id, url, title and employer (scrubbed of telephones and e-mail
addresses), position type, level, places, salary (min and max as numbers, or negotiable),
expires (date only). The API names no currency; the job card prints the figure followed by
«₮» (`/_nuxt/6f3e79d.js`), so a figure carries `salary_currency: "MNT"`. The query names
nothing else. The bundle's own field list also carries
description, responsibility, benefits and requirement, and an applicant/CV block; none is
asked for.

**Exit codes:** 2 — page 0 failed or carried no `jobFilter.content`, after one re-read
(a GraphQL error included); 6 — a later page failed, or an ad could not be read.
