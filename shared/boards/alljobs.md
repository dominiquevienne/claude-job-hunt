# Board measurement — AllJobs (`www.alljobs.co.il`, Israel): the country's largest board — **«35,730 משרות באתר» stated**, and its current-jobs sitemaps list 35766 ids; but the search and advertisement pages answer the declared client with a Radware bot challenge, so no adapter is built (bound 2: a challenge is not worked around)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.alljobs.co.il, alljobs.co.il -->
<!-- script: none -->
<!-- countries: IL -->
<!-- content: indeterminate · **NO ROUTE (pilot, 2026-12-09): the declared client is served Radware's browser check, so a tab that «shows none» has RESOLVED it — the Vercel Checkpoint case; bound 0 needs a tab served with no interstitial, not one that passes by itself. What the tab read stays a measurement: 2026-12-09 13:34:59–13:36:20 UTC, bound 0 — no Radware check shown: `/` served (201 849 B, 119 links to `SearchResultsGuest.aspx`); the page's own first search link followed by a click (a «work from home» list, «80 משרות»), then its own pager links to pages 2 and 3, 5 s apart: 30 + 30 + 20 advert links, 79 distinct `JobID`s, no page 4 offered** — one list walked to its end; the 35 730 of the root are not summed from lists · 2026-12-09 -->
<!-- content: indeterminate · **2026-12-07 12:17–12:20 UTC (#1526): the rules (1 818 B) leave `*` open on `/`, `/Search/` and `/SearchResultsGuest.aspx`; the sitemap index (IIS) lists `JobsActual_PC_0…7.xml` — 7 × 5 000 + 766 = 35766 distinct `UploadSingle.aspx?JobID=<n>`, lastmods mostly 2026-12, against the 35,730 the root states (36 more, 0.1 %). But `SearchResultsGuest.aspx?page=1` and the advertisement `UploadSingle.aspx?JobID=5192561` both answered 200 with `server: rdwr` and the 118 266-byte «Radware Page — Verifying your browser before proceeding…» (`validate.perfdrive.com`), on one read each — the same size as the second root read of 07:24 UTC. The sitemaps carry only addresses: an adapter would emit ids without title or employer. Not worked around (bound 2); not declared closed (the owner's to declare)** · 2026-12-07 -->
<!-- witness: the page states «35,730 משרות באתר» · 2026-12-07 -->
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

## The tab of 2026-12-09 (#1526) — a measurement, not a route

**Withdrawn as a route the same day (pilot):** the client gets Radware's check; Chrome running
it unseen is solving it, and a challenge is never solved. Bound 2 holds. What follows is what
the tab read, kept as a dated measurement.

The Radware check that answers the declared client **is not shown to a real browser**: in the
user's Chrome (`navigate` once on `/`, then only the page's own links, 5 s apart), the root,
`SearchResultsGuest.aspx` and its pages 2 and 3 were served with no check (bound 0).

**What the recipe would have been** (not a route). Open `/`; follow a list link the page itself offers (`SearchResultsGuest.aspx…`)
or the one the user chose; read the advert links (`UploadSingle.aspx?JobID=…`, 30 a page);
follow the page's own pager links until none is offered; stop at the first check or widget.
**Advert links open in a new tab** (`target="_blank"`) — read the `JobID` from the list, do not
click through.

**Measured:** the first list the root links («work from home», stating «80 משרות»), pages 1–3:
**79 distinct JobIDs of 80 stated**. **The gap of 1 is not explained**: no duplicate was counted twice (the ids are a set), and whether one advert is stated but not linked, or linked under a form our selector missed, was not established. The count is that list's, not the board's: the root's
35 730 and the sitemaps' 35 766 are not reached by one list, and no list is composed.
