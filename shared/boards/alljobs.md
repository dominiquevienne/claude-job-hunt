# Board measurement — AllJobs (`www.alljobs.co.il`, Israel): the country's largest board — **«35,489 משרות» stated on its root in a real tab on 2026-12-10, read there without a visible challenge**; the search pages answer the declared client with a Radware check, so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: www.alljobs.co.il, alljobs.co.il -->
<!-- script: none -->
<!-- countries: IL -->
<!-- terms-read: forbids-automation · https://www.alljobs.co.il/UserAgreement.aspx · 2026-12-11 -->
<!-- content: measured · **a real tab, 2026-12-10: `/` served at 07:26:06 UTC, «35,489 משרות באתר», 289 links, no challenge shown; at 07:30:22 UTC the page's own link to the student list, clicked, gave «1,697 משרות» and 30 distinct `JobID`s.** The stated total and the list are the site's figures; no walk of the whole board was made · 2026-12-10 -->
<!-- content: indeterminate · **2026-12-09 13:34:59–13:36:20 UTC, bound 0 — no Radware check shown: `/` served (201 849 B, 119 links to `SearchResultsGuest.aspx`); the page's own first search link followed by a click (a «work from home» list, «80 משרות»), then its own pager links to pages 2 and 3, 5 s apart: 30 + 30 + 20 advert links, 79 distinct `JobID`s, no page 4 offered** — one list walked to its end; the 35 730 of the root are not summed from lists · 2026-12-09 -->
<!-- content: indeterminate · **2026-12-07 12:17–12:20 UTC (#1526): the rules (1 818 B) leave `*` open on `/`, `/Search/` and `/SearchResultsGuest.aspx`; the sitemap index (IIS) lists `JobsActual_PC_0…7.xml` — 7 × 5 000 + 766 = 35766 distinct `UploadSingle.aspx?JobID=<n>`, lastmods mostly 2026-12, against the 35,730 the root states (36 more, 0.1 %). But `SearchResultsGuest.aspx?page=1` and the advertisement `UploadSingle.aspx?JobID=5192561` both answered 200 with `server: rdwr` and the 118 266-byte «Radware Page — Verifying your browser before proceeding…» (`validate.perfdrive.com`), on one read each — the same size as the second root read of 07:24 UTC. The sitemaps carry only addresses: an adapter would emit ids without title or employer. Not worked around (bound 2); not declared closed (the owner's to declare)** · 2026-12-07 -->
<!-- witness: the page states «35,730 משרות באתר» · 2026-12-07 -->
<!-- route: browser · 35489 · 2026-12-10 -->
<!-- terms: forbids-automation · § 4 and § 5, with a penalty of 1 000 shekels for each breach · 2026-12-11 -->

## Refused in writing by the publisher

The terms set a sum of money for each breach of § 5:

> «ישלם המשתמש למפעילה פיצוי קבוע ומוסכם מראש בסך של 1,000 ש"ח לכל הפרה»

In English: the user will pay the operator fixed compensation, agreed in advance, of 1,000 shekels for each breach.

<https://www.alljobs.co.il/UserAgreement.aspx>, read 2026-12-11 in a tab.

§ 5 allows using the content to look for work, privately and personally, and nothing else: «משתמש רשאי להשתמש בתוכן, בפונקציות ובפלטפורמות אך
ורק לצורך חיפוש עבודה». § 4 forbids copying or publishing the content, whole or in part, without written permission: «אין
להעתיק ו/או לפרסם את התוכן, במלואו או בחלקו».

**The reading:** no robot is named in what was searched, and looking for work for one person is the use § 5 allows. But this
plugin keeps a copy of an advert in the user's own register, which § 4 can be read to forbid, and the user would be the one to
pay. That risk is not taken in their place.

Held: the publisher sets a penalty for each breach, and this plugin keeps the board off while its maintainer decides whether the user may go past such a clause.

**Off by default, and held.** Even the line `boards.alljobs.terms_acknowledged: true` in the user's `config.yml` does not open this
board for now (`shared/setup.md` 5j): `checked_run.py tab alljobs` answers «off», no tab is opened on it, and the scan report names
it as not read, with the clause. What follows was measured before the sentence was found (#2273).

## What was measured

**Measured for #1526, 2026-12-07 12:17–12:20 UTC — the adapter is not built.**

```
GET https://www.alljobs.co.il/robots.txt                     200, 1 818 B (IIS) — * open bar login, uploads, partner pages, the native API
GET https://www.alljobs.co.il/                               200 ×2 (IIS, 162 888 / 163 023 B)
GET https://www.alljobs.co.il/sitemap/sitemap.xml            200 (IIS) — Companies, JobsActual_Mobile_0…7, JobsActual_PC_0…7, search results
GET …/sitemap/JobsActual_PC_0.xml … _7.xml                   200 ×8 (IIS) — 35 766 distinct JobIDs
GET …/SearchResultsGuest.aspx?page=1&position=&type=&city=&region=   200, server: rdwr, 118 266 B — «Radware Page», a browser check
GET …/Search/UploadSingle.aspx?JobID=5192561                  200, server: rdwr, 118 266 B — the same check
```

**A challenge is a refusal at the transport, not a written one**: it is
recorded and not worked around (bound 2), and it does not make the host
«closed» — that is the owner's to declare. The sitemap count (35 766) and the
stated count (35,730) differ by 36, 0.1 %. *Not measured:* whether the
browser route (bound 0, the challenge seen from a real browser) passes, and
what the Mobile sitemaps add.

## The country search that found it

**Found by the Israel search of #1374 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:24–07:26 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1374; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.alljobs.co.il', '/')   open, certain
GET https://www.alljobs.co.il/              200 ×2 — «35,730 משרות»
```

*Observed without concluding:* the two reads came from two different servers
(IIS, then Radware) with different bodies; what the smaller one omits is
unmeasured.

## The tab of 2026-12-09 (#1526), and the route restored on 2026-12-10

**Withdrawn as a route on 2026-12-09 (pilot), restored on 2026-12-10.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
The tab was read again on 2026-12-10 (07:26:06 and 07:30:22 UTC): no check was shown.

The Radware check that answers the declared client **is not shown to a real browser**: in the
user's Chrome (`navigate` once on `/`, then only the page's own links, 5 s apart), the root,
`SearchResultsGuest.aspx` and its pages 2 and 3 were served with no check (bound 0).

**The recipe.** Open `/`; follow a list link the page itself offers (`SearchResultsGuest.aspx…`)
or the one the user chose; read the advert links (`UploadSingle.aspx?JobID=…`, 30 a page);
follow the page's own pager links until none is offered; stop at the first check or widget.
**Advert links open in a new tab** (`target="_blank"`) — read the `JobID` from the list, do not
click through.

**Measured:** the first list the root links («work from home», stating «80 משרות»), pages 1–3:
**79 distinct JobIDs of 80 stated**. **The gap of 1 is not explained**: no duplicate was counted twice (the ids are a set), and whether one advert is stated but not linked, or linked under a form our selector missed, was not established. The count is that list's, not the board's: the root's
35 730 and the sitemaps' 35 766 are not reached by one list, and no list is composed.
