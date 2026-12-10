# Board measurement — Fuzu, Hargeisa (`www.fuzu.com`, Somaliland): the East African board's Hargeisa page — the declared client gets a challenge, a connected tab is served the page directly, and it says «0 jobs found»; no route is written — a route to nothing is not a coverage

<!-- verified: 2026-12-10 -->

<!-- hosts: www.fuzu.com, fuzu.com -->
<!-- script: none -->
<!-- countries: SOL -->
<!-- terms-read: forbids-automation · https://www.fuzu.com/legal/terms · 2026-12-10 -->
<!-- content: measured · **re-read in a tab on 2026-12-10 at 07:30:10 UTC: `/job/hargeisa` served with no challenge shown, «0 jobs found», «No suitable work found»** — still the board's state, so still no route · 2026-12-10 -->
<!-- content: measured · **a connected tab, 2026-12-08 13:05:04Z, was served `/job/hargeisa` directly — no interstitial** (only Cloudflare's passive `/cdn-cgi/challenge-platform/scripts/jsd/main.js`, no page in front) — titled «Jobs in Hargeisa, Somaliland…» and stating **«0 jobs found»**, re-read after 4 s: still 0. **Control, 13:05:25Z: `/job` in the same tab states «1101 jobs found» and renders 10 adverts** — the list renders, so Hargeisa's zero is the board's state, not a rendering failure · 2026-12-08 -->
<!-- witness: the page's own «0 jobs found», with the control «1101 jobs found» on `/job` — a statement of the board, not our count · 2026-12-08 -->
<!-- content-2026-12-07: indeterminate · **`https://www.fuzu.com/job/hargeisa` 403 ×2 (5 512 B, the body varies), Cloudflare, «Just a moment...», `challenge-platform` in the body. Rules open for this path. A search showed one Hargeisa listing (apply by 12 Nov 2026)** · 2026-12-07 -->
<!-- witness-2026-12-07: none read · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:32Z: «use automated tools to scrape or misuse platform data». No script is shipped, and no request goes to this host (#2273).

**Found by the Somaliland search of #1383 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:49–08:53 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1383; no
composed host names. *A measurement, not an adapter.*

```
GET https://www.fuzu.com/job/hargeisa   403 ×2 — Cloudflare challenge
```

## Tab measurement, 2026-12-08

Lot du pilote du 08.12 (cd), règle d'`ab` : un onglet connecté, `navigate` seul, sans rechargement, interstitiel, widget ni case cochée — page servie = borne 0 et la route navigateur compte ; « Un instant… » / Turnstile = borne 2, onglet abandonné. Garde prise sur l'URL exacte (`allowed()` True) dans un appel distinct, avant l'onglet. `/job/hargeisa` was served without a challenge (13:05:04Z) and says **0 jobs found**; the unfiltered `/job` says 1101 in the same tab, so the zero is a measurement and not a misreading. A zero is the board's state today (#1398), not a failure — and `route: browser · 0` is refused by the suite («a route to nothing is not a coverage»), so the card carries the measured zero and no route: the browser route is established, the coverage is not.
