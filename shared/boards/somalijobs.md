# Board measurement — Somali Jobs (`somalijobs.com`, Somaliland / Somalia): **58 jobs read in a real tab on 2026-12-10, the whole list by scrolling**, 10 of them placed in Somaliland; the page builds its list by script, so the route is the browser

<!-- verified: 2026-12-10 -->

<!-- hosts: somalijobs.com -->
<!-- script: none -->
<!-- countries: SOL SO -->
<!-- terms-read: unreadable · https://somalijobs.com/terms-of-use · 2026-12-20 -->
<!-- content: measured · **a real tab, 2026-12-10 07:46:47 then 07:47:55 UTC: `/jobs` shows 20, 40, then 58 distinct `/jobs/<place>/<id>/<slug>` links, stable over two more scrolls, twice.** By the place in the address: Hargeisa 5, Erigavo 1, «somaliland» 1, «somalia-and-somaliland» 3; Mogadishu 12, «somalia» 7, other Somali towns and Puntland; about 18 in Kenya, Ethiopia, Djibouti, Egypt or «east-africa» · 2026-12-10 -->
<!-- content: measured · **`https://somalijobs.com/` 200 ×2 (48 291 B, the body varies), Cloudflare, «Home - Somali Jobs»; 8 mentions of Somaliland or Hargeisa against 6 of Somalia or Mogadishu. `/jobs` 200 ×2 (41 115 B), no offer link in the HTML. The rules path answers 400, no rules read (`certain: False`). The country page had recorded HTTP 400 on 2026-09-04** · 2026-12-07 -->
<!-- witness: none — no total is stated; the list stopped at 58 on both passes · 2026-12-10 -->
<!-- route: browser · 58 · 2026-12-10 -->
<!-- counts: SOL 10 · 2026-12-10 -->
<!-- witness-before: none — the list is not in the HTML · 2026-12-07 -->

## The tab of 2026-12-10: the route

The owner decided on 2026-12-10: **read it in Chrome**. The page sends its own value itself; our client never sends it, and it is
not extracted from the tab, printed or stored. No script. At most 10 actions, stop at the first sign-in or visible challenge.

**The recipe.** Open `/jobs`; scroll to the bottom until the number of links stops (two scrolls here).

- **Only `/jobs` is a list of jobs.** `/search` mixes jobs, `/tenders`, `/opportunities` and courses: those are counted apart,
  never as jobs. None was on `/jobs`.
- **The place in the address decides the country**, and the board also lists posts in Kenya, Ethiopia, Djibouti and Egypt.
- **The closing date is inside the advert's text**, when there is one («Closing Date 12/20/2026»). It was read on one card
  only: the number still open among the 58 is not established. No advert was opened.

## Before the decision (2026-12-07 and 2026-12-08)

**Found by the Somaliland search of #1383 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:49–08:53 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1383; no
composed host names. *A measurement, not an adapter.*

```
GET https://somalijobs.com/       200 ×2
GET https://somalijobs.com/jobs   200 ×2 — an application shell
```

The application's own data call needs a value the page hands out: the tab replaces it.

## The terms of use have not been read

Tried on 2026-12-11 (#2273). The page of terms, linked by the site, answered HTTP 400 on the only attempt. Not read is not forbidden: they are to be read before any script.

**Tried again on 2026-12-20, and the cause is now known: the site's own legal links are broken.** The home page
(read at 10:36Z) links only `/about-us`, `/privacy-policy` and `/terms-of-use`. `/terms-of-use` (10:36:19Z) and
`/privacy-policy` (10:36:34Z) both answer **400 with the site's own «404 | Page not found» page** (2 609 B). There
is no other legal page linked, and no address is guessed. The terms stay `unreadable`. This changes nothing for
the route: it is the browser, by the owner's decision of 2026-12-10 (#1576), because the list's own call carries a
`CSRF-Token` (Q60).
