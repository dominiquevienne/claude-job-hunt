# Board measurement — Ísland.is (`island.is`, Iceland): «Laus störf», the vacancies the Directorate of Labour (Vinnumálastofnun) publishes on the State portal — **the declared client gets a static CloudFront 403 everywhere, a real browser is served the list (10 a page) and its data call states `total: 23`**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: island.is, www.starfatorg.is, starfatorg.is, vinnumalastofnun.is -->
<!-- script: none -->
<!-- countries: IS -->
<!-- terms-read: no-clause · https://island.is/s/stafraent-island/notendaskilmalar-islandis-terms-and-conditions-stefnur-og-skilmalar-1/notendaskilmalar-island-is · 2026-12-10 -->
<!-- content: measured · **a browser tab is served `https://island.is/s/vinnumalastofnun/laus-storf` («Laus störf | Vinnumálastofnun»), 10 vacancies a page with deadline, title and employer, teaser, employment rate, region and the EURES tag, pager 1, 2, 3; its own data call `GET /api/graphql?operationName=GetGenericListItems` (`genericListId 2JaZ1n1FDssBF7MskxfPDq`, `orderBy PUBLISH_DATE`, `size 10`) states `total: 23`; tab 10:47:36–10:48:46 UTC. The declared client gets 403 (919 B) «Request blocked» (CloudFront) on the rules file and on `/skoda-laus-storf`, twice each at 10:47:04Z, the bodies identical up to the `Request ID` (byte 820) — a static refusal, not a challenge** · 2026-12-08 -->
<!-- content: indeterminate · **`https://island.is/skoda-laus-storf` 403 ×2 (919 B, md5 moving, `server: CloudFront`), «ERROR: The request could not be satisfied … Request blocked»; `https://www.starfatorg.is/` redirects to `https://island.is/starfatorg` and `https://vinnumalastofnun.is/` to `https://island.is/redirects/vinnumalastofnun.is/` — both the same 403. `/robots.txt` answers the same 403 (`certain: False`). Under the labour-market law the Directorate keeps the register of vacancies for the whole country** · 2026-12-07 -->
<!-- witness: the data call's own `total: 23`, read in the tab (Apollo cache of `getGenericListItems`, page 1, size 10) — 23 against 10 cards on page 1 and a pager of three pages · 2026-12-08 -->
<!-- route: browser · 23 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->
## Measured 2026-12-08 — bound 0 settled: the 403 is aimed at the client, and the browser is served

**Read for #1455, 2026-12-08 10:47:04–10:48:46 UTC, the bounds of
`shared/robots-policy.md` in order.**

```
our declared client  robots.txt, /skoda-laus-storf  403 ×2 each, 919 B   10:47:04Z
                     bodies identical up to byte 820 — the CloudFront Request ID
a real browser       /skoda-laus-storf  «Auglýst störf hjá Vinnumálastofnun»   10:47:36Z
                     → /s/vinnumalastofnun/laus-storf  «Laus störf | Vinnumálastofnun»
                     10 vacancies on page 1, pager 1 · 2 · 3, no challenge
data call (in tab)   GET /api/graphql?operationName=GetGenericListItems   total: 23
```

- **Bound 0** — the refusal is static (one body, a moving request id), and a
  browser is served the board: **aimed at our client, not at everyone.**
- **Bound 1** — `robots.txt` answers 403 to us; since #283 that is an absence
  of rules, `certain: False`. **No `Disallow` was read** on the path.
- **Bound 2** — no antirobot control: nothing to defeat.

### The recipe a sweep follows

1. Open `https://island.is/s/vinnumalastofnun/laus-storf` in the user's
   browser (the guard on that exact path first).
2. Each card is a link `/s/vinnumalastofnun/laus-storf/<slug>`; the slug ends
   with the application deadline (`…-16-12-2026`). Read from the card: the
   deadline (the date above the title), the title — **«<role> - <employer>»**,
   the employer after the last « - » —, the teaser, the employment rate
   («100%»), the region («Höfuðborgarsvæðið»…) and the «Eures» tag when shown.
3. Page with the list's own pager (1 · 2 · 3 on 2026-12-08, 10 a page).
4. **The witness** is the list's data call, `getGenericListItems` → `total`,
   readable in the tab; pass it as `--witness` to `checked_run.py browser
   island-is` with the cards read.

**Not established**: what an advert page adds (none was opened — it may carry
a contact); whether the filters the call sends by default (`svaedi`,
`starfshlutfall`, `eures`, `stoerf-erlendis`) cover every vacancy or leave some
out — 23 is what the page itself asks for. `www.starfatorg.is` (the State's own
vacancies) redirects to `island.is/starfatorg` and was not measured in the tab.

**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
GET https://island.is/skoda-laus-storf   403 ×2 «Request blocked» (CloudFront)
GET https://www.starfatorg.is/           → island.is/starfatorg, 403
GET https://vinnumalastofnun.is/         → island.is/redirects/…, 403
GET https://island.is/robots.txt         403
```

**A transport refusal does not stop the browser route** (`shared/robots-policy.md`),
under its bounds: whether the 403 aims at this client or at everyone, and no
written `Disallow` read — both are the next measure.
