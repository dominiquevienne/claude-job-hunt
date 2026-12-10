# Board measurement — 108.jobs (`108.jobs`, Laos): «the No.1 job site in Laos» — **165 open adverts stated and 165 read in a real tab on 2026-12-10, without a visible challenge**; our client gets a Vercel checkpoint (429), so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: 108.jobs -->
<!-- script: none -->
<!-- countries: LA -->
<!-- terms-read: personal-use · https://108.jobs/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10: `/` served at 07:26:16 UTC with no challenge shown; `/job-search`, the page's own link, states 165 open adverts and reveals them by scrolling: 31, 58, 86, 112, 140, then 165 distinct `/job_detail/<id>` links, stable over three more scrolls (07:29:36 UTC).** No closing date shown is in the past · 2026-12-10 -->
<!-- content: indeterminate · **the root answers HTTP 429, 32 231 then 32 217 B, md5 bb5ddad0fd73 / 94e111df66dd — a «Vercel Security Checkpoint» page (Vercel's attack-challenge mode: a browser executes a script before the site is served) — under the declared identity, twice; the rules file answers the same, so no rule could be read (absence of rules, `certain: False`, #283); nothing of the board was read** · 2026-09-17 -->
<!-- witness: none — nothing was served · 2026-09-17 -->
<!-- route: browser · 165 · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:42Z: «Users may not reproduce or redistribute any part of the platform without permission.». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**The list’s source**, a tab, 2026-12-10 at 19:18Z and 20:25Z, no challenge shown: `/job-search` fills itself by scrolling, 15 rows at a time, and states 161 open rows. **Tenders are in that list too** (3 of 45 rows read): count them apart. The site serves our client a challenge (429), so **the tab stays the route**.

**Found by the Laos search of #602 (a country never searched), measured
2026-09-17 13:49–13:51 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, two public resolvers on a DNS
negative.** The method is written on #602: one search naming the country's
boards and agencies (the UN aggregators left aside), no composed host
names. *A measurement, not an adapter.*

```
GET https://108.jobs/robots.txt   429, the checkpoint page — no rules readable
GET https://108.jobs/             429, 32 231 B, md5 bb5ddad0fd73 ; 429, 32 217 B, md5 94e111df66dd — «Vercel Security Checkpoint»
```

**A challenge, the `revolico` / `mabumbe` class**: the fingerprint moves at
near-constant size and the page asks a browser to run a script. The plugin
neither defeats it nor asks the user to (borne 2). *Whether a real browser
is served past it without a click is a browser-time question* — Revolico
and Mabumbe were, on 2026-09-14; the browser was not connected on this day.
INDÉTERMINÉ; the issue says what blocks.

## The tab of 2026-12-10

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/`, follow «ຄົ້ນຫາວຽກ» (`/job-search`), bring the last advert into view until the
count stops, about 2.5 s apart. Each card shows its publication and closing dates (`10/Dec/2026 - 25/Dec/2026`).

**Kept apart, never read as adverts:** the tenders (`/bidding`) and the posts taken from social networks
(`/facebook-search`). Profiles (`/profile`) are never opened.
