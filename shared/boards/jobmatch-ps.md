# Board measurement — JobMatch.ps (`www.jobmatch.ps`, Palestine): the Ministry of Labour's job-matching portal — **15 adverts read in a real tab on 2026-12-10, 5 a page, pager to 43**; the page reads them with its own key, so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobmatch.ps, jobmatch.ps, api.jobmatch.ps -->
<!-- script: none -->
<!-- countries: PS -->
<!-- terms-read: personal-use · https://www.jobmatch.ps/terms-and-conditions · 2026-12-13 -->
<!-- content: measured · **a real tab, 2026-12-10 07:47:22 UTC: `/jobs` served with no sign-in and no challenge; pages 1, 2 and 43 hold 5 adverts each, 15 distinct titles.** The dates shown run from 07-12-2026 (pages 1 and 2) down to 31-12-2025 (page 43): old adverts stay on the list, and no closing date is shown · 2026-12-10 -->
<!-- content: indeterminate · **`https://www.jobmatch.ps/` 200, 2 388 B, «Job Match», an empty `#app` and one module `/assets/e-index-…js` (2 512 895 B, fetched under the guard at 14:42:40 UTC): an axios client with `baseURL https://api.jobmatch.ps/api/v1` whose request interceptor sets an `X-API-Key` header on every call; the public routes are `jobs.base /jobs`, `jobs.search /jobs/search`, `jobs.featured /jobs/featured`, `jobs.detail /jobs/<id>`. The API was NOT called: route needs the page's key, decision pending** · 2026-12-08 -->
<!-- witness: none — no total is stated; 43 × 5 = 215 is the pager's bound, not a count · 2026-12-10 -->
<!-- route: browser · 15 · 2026-12-10 -->
<!-- witness-before: none — nothing read from the API; a press interview (Anadolu, 2026) reports about 590 000 registered job seekers and 42 000 businesses — reported, not measured · 2026-12-08 -->

## The tab of 2026-12-10: the route

The owner decided on 2026-12-10: **read it in Chrome**. The page sends its own value itself; our client never sends it, and it is
not extracted from the tab, printed or stored. No script. At most 10 actions, stop at the first sign-in or visible challenge.

**The recipe.** Open `/jobs`; read the cards (title, employer, date, city); follow the numbered buttons, 5 cards a page.

- **The cards carry no link**: there is no advert address to give. Say so, and give the title and the employer.
- **The date is not labelled**, and nothing says an advert is still open. Keep the recent ones and say the date.
- **Part of the list is abroad**: hospitals in Qatar and a company in the Emirates are on pages 1 and 2. One card can hold
  several posts (a chamber of commerce listing openings in local factories).
- «تقدم الآن» (apply) and the sign-in buttons are never clicked.

## Before the decision (2026-12-07 and 2026-12-08)

**Found by the search of the countries at zero (the pilot's list of 2026-12-08),
measured 2026-12-08 14:40–14:42 UTC by the declared client, the guard on the exact
path first, `bin/fetch-body.py`.**

```
rules        /robots.txt                 serves the shell — no rules, `certain: False` (#283: open)
the front    /                           200, 2 388 B — «Job Match», an empty #app
the bundle   /assets/e-index-…js         200, 2.5 MB — baseURL https://api.jobmatch.ps/api/v1,
                                         an X-API-Key set by the interceptor on every request
```

## Why no call was made

The key is written in the public bundle and sent by every visitor's browser —
the same shape as ZRSZ (`ess.gov.si`), where the owner decided (Q23, 2026-12-08)
that an adapter may send the key the page sends to everyone. **The pilot did not
extend Q23 to this host: it was the owner's question, asked on 2026-12-08; the decision of 2026-12-10 is above.** Nothing
is sent to `api.jobmatch.ps`. The key is never printed nor
written — not here, not in the issue.

## What the terms of use say

Read on 2026-12-13, in a tab (the page is nearly empty without a browser): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«شروط الاستخدام» (terms of use), under «حقوق الملكية الفكرية» (intellectual property): the design, logo, software,
texts and images belong to the platform, «ويُمنع نسخها و/أو إعادة توزيعها دون إذن مسبق من وزارة العمل» (copying or
redistributing them is forbidden without the prior permission of the Ministry of Labour). No robot is named. **The
reading applied** (pilot, 2026-12-13, as for Nortempo, Cyprus Work, Job.is and Daleel Madani): a clause on copying that
names no robot is read at its narrowest; one person reading adverts for their own use redistributes nothing.
