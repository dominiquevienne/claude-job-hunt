# Board measurement — HelpLavoro (`helplavoro.it`, Italy): the declared client's connection is reset, a connected tab is served the site — its rules refuse AI crawlers BY NAME and leave `*` open — and a regional list states «500 risultati»; `route: browser`, no script

<!-- verified: 2026-12-08 -->

<!-- hosts: www.helplavoro.it, helplavoro.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: no-clause · https://www.helplavoro.it/condizioni-utilizzo.html · 2026-12-13 -->
<!-- content: measured · **a connected tab, 2026-12-08, was served `/robots.txt` (13:45:38Z), `/` (13:45:48Z) and `/offerte-di-lavoro-in-lombardia.html` (13:46:29Z) directly — no interstitial.** The rules name GPTBot, ClaudeBot, Claude-Web, Claude-SearchBot, anthropic-ai and 15 other agents in one group with `Disallow: /`; `Claude-User` is not named and falls under `*`: `Allow: /`, `Disallow: /*-pagina*-pagina*`, `Crawl-Delay: 1` (`group_for(…, agents=('claude-user',))` → `*`; decision of 2026-09-07: a refusal naming ClaudeBot does not bind Claude-User). The root is an index of regions and provinces; the Lombardy list states **«500 risultati»**, 29 adverts on page 1 under `/offerte-di-lavoro-<employer>/…`, pager `-paginaN.html`; no JSON-LD. The declared client still gets `Connection reset by peer` (02:38Z) · 2026-12-08 -->
<!-- witness: «500 risultati» on the Lombardy list alone, read once in a tab — a round figure that may be a display cap; a FLOOR for the board, not its size · 2026-12-08 -->
<!-- route: browser · 500 · 2026-12-08 -->
<!-- content-2026-10-06: measured · **read 2026-10-06: the root does not complete — `URLError: [Errno 54] Connection reset by peer`.** *A reset is neither a refusal nor a permission: it is INDETERMINATE, and §2 sexies says an undetermined is a measurement to redo.* Both host forms publish no readable rules (`state: no-rules`, `certain: False`), which under the 2026-09-13 decision is an absence of rules and therefore open; neither writes a **`Crawl-delay`**, so the 2 s of our own pace apply. **This is NOT the 2026-09-18 «does not answer» case: that rule and its 2026-10-06 extension cover a PUBLIC employment service, national or regional, and this is a private generalist — so it gets an OPEN issue with the undetermined as its reserve, not a motivated `blocked`.** What remains: a second attempt from a different moment, and the two sitemaps the country page says it declares · 2026-10-06 -->
<!-- witness-2026-10-06: none — a reset connection states nothing at all · 2026-10-06 -->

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

Pilot's batch of 08.12 (cd), `ab`'s rule: a connected tab, `navigate` only, with no reload, interstitial, widget or ticked box. A page served = limit 0, and the browser route counts. «Just a moment» / Turnstile / captcha = limit 2, tab abandoned. The guard was taken on the exact URL before the tab, and where the client could not read the rules, they were READ IN THE TAB first. The rules (590 B) were read in the tab: a named group refuses AI crawlers — ClaudeBot among them — and `*` is open, with `Crawl-Delay: 1`. Our fetch token, `Claude-User`, is not named. Under the decision of 2026-09-07 it falls under `*`, and the intent of a refusal is honoured on PATHS, never on tokens; **the owner may want to rule on this file specifically**, as Q21 refused a consent route where the rules ban AI crawlers. The Lombardy list was served: «500 risultati». The count is per region, and 500 looks like a cap.

## What the terms of use say

Read on 2026-12-13, in a tab (our client got no answer): the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in Italian too) were searched, then their paragraphs read.

«Condizioni di utilizzo per aziende inserzioniste e utenti»: rules on registering, publishing an advert and posting a CV; § 13 lets Helplavoro allow search engines and partner sites to index the adverts. No robot, no rule on reading or copying the adverts is named.
