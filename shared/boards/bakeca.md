# Board measurement — Bakeca (`bakeca.it`, Italy): the classifieds board's employment section — the declared client is refused (403) and a connected tab is served the section directly: «62.126 annunci»; `route: browser`, no script

<!-- verified: 2026-12-08 -->

<!-- hosts: www.bakeca.it, bakeca.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: personal-use · https://www.bakeca.it/info/termini/ · 2026-12-13 -->
<!-- content: measured · **the section is `/annunci/offerte-di-lavoro/`, not `/offerte-lavoro/`** — that path, measured on 2026-10-06, serves the HOME page in a tab. A connected tab, 2026-12-08 13:06:47Z, was served the section directly — no interstitial — titled «Offerte di Lavoro in Italia…», stating **«62.126 annunci»**, 25 adverts on the page under `/dettaglio/<category>/…`, no JSON-LD `JobPosting`. The declared client: HTTP 403, 15 452 B, on the same section the same minute (13:09Z) · 2026-12-08 -->
<!-- witness: the section's own «62.126 annunci», read once in a tab — a statement of the board, not our count · 2026-12-08 -->
<!-- route: browser · 62126 · 2026-12-08 -->
<!-- content-2026-10-06: measured · **read 2026-10-06: the rules OPEN this path and the transport REFUSES it** — `/offerte-lavoro/` answers **HTTP 403 with 15 568 B** under the declared identity, while both host forms serve a rules file (`state: read`, `certain: True`) with no refusal naming us and **no `Crawl-delay`**. *That is the 2026-09-07 configuration exactly: the host has written that it opens our path, and the firewall does not contradict it — it does not know who we are.* **So this is a browser-route CANDIDATE and not a closed board — but borne 0 is NOT yet satisfied: the refusal body must be fetched TWICE to see whether its fingerprint moves, and compared against an unrelated host's refusal, before anything is concluded about who the 403 aims at.** Until that is done the route is undetermined, and an undetermined is never a renunciation · 2026-10-06 -->
<!-- witness-2026-10-06: none — a 403 states nothing about the board's size · 2026-10-06 -->

## Measured 2026-10-06 under the declared identity, one guard per host form

Opened under **#949**, tranche 2 — the six Italian generalists and classifieds.
*The owner opened the campaign by tranches on 2026-10-06, verbatim « oui, ouvre
#949 par tranches, commence par l'Italie ».*

**The guard was taken on EVERY host form separately, in a turn distinct from the
retrieval, because `robots.txt` binds a HOST and not a brand.** *Thirteen forms
were guarded across this tranche and they returned THREE different states —
`read`, `no-rules` and `unrecognised` — all open, which is why `state` and not
the verdict is what each card records.*

**No adapter is declared here, and that is the finding rather than an
omission.**

## Tab measurement, 2026-12-08

Lot du pilote du 08.12 (cd), règle d'`ab` : un onglet connecté, `navigate` seul, sans rechargement, interstitiel, widget ni case cochée — page servie = borne 0 et la route navigateur compte ; « Un instant… » / Turnstile = borne 2, onglet abandonné. Garde prise sur l'URL exacte (`allowed()` True) dans un appel distinct, avant l'onglet. The list lives at `/annunci/offerte-di-lavoro/` (the «Lavoro» link of the home page); `/offerte-lavoro/`, the path of 2026-10-06, renders the home page. The section was served without a challenge at 13:06:47Z: **«62.126 annunci»**, 25 adverts a page. The HTTP client still gets 403 there (15 452 B, 13:09Z), so the browser route is the one that counts. No adapter.

## What the terms of use say

Read on 2026-12-13, in a tab (our client gets 403 on the home page): the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in Italian too) were searched, then their paragraphs read.

«Termini e condizioni d'uso», § 4 «Diritti riservati»: «è, pertanto, vietata la riproduzione e/o l'utilizzazione, integrale o parziale, a titolo gratuito od oneroso, di qualsivoglia risorsa del sito» (reproducing or using any resource of the site is forbidden); users also undertake not to reproduce or distribute copyright material without the right to. No robot is named. **The reading applied:** a clause on copying that names no robot is read at its narrowest; one person reading adverts for their own use reproduces nothing.
