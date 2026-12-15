# Board measurement — Monster Italia (`monster.it`, Italy): there is no Italian job list any more — `monster.it` redirects to `www.monster.com/it/`, a CV-builder page whose only job link leads to the US site

<!-- verified: 2026-12-14 -->

<!-- hosts: www.monster.it, monster.it, www.monster.com -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: forbids-automation · https://www.ilcvperfetto.it/termini-di-utilizzo · 2026-12-12 -->
<!-- terms: forbids-automation · scraping · 2026-12-12 -->
<!-- route: none · fermé toutes voies — déclaré fermé par le propriétaire le 14.12.2026 (verbatim, réponse 3 de la série du 14.12 : « 3. oui » ; question posée : Monster Italie et Monster France déclarés fermés, la redirection menant à un outil de CV sans annonces) — `monster.it` redirects to `www.monster.com/it/`, a CV-builder page with no advert · 2026-12-14 -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 10.12.2026, par OBJET et non par classe (§2 sexies), Q26 — there is no Italian job board there any more: `monster.it` redirects to a CV-builder page with no advert (measured 2026-12-08, #1063) · 2026-12-10 -->
<!-- content: measured · **a connected tab, 2026-12-08 13:45:25Z: `https://www.monster.it/robots.txt` was REDIRECTED to `https://www.monster.com/it/`**, served directly (no interstitial), titled «Monster e ilCVperfetto CV online»: 1 159 characters announcing a CV builder in partnership with ilCVperfetto, with no advert, no search and no count. Its one job link, «Trova il tuo prossimo lavoro», points to `https://www.monster.com/` (the US site). The declared client got CloudFront 403s on every address the same morning (02:37Z, #1063). **No Italian list exists to route to** · 2026-12-08 -->
<!-- witness: none — the page lists no advert and states no figure · 2026-12-08 -->
<!-- content-2026-10-06: measured · **read 2026-10-06: `www.monster.it/` answers HTTP 403 with 774 B** under the declared identity. **AND THE REDIRECTION IS TWO HOSTS, NOT AN ARROW: `monster.it` publishes NO readable rules (`state: no-rules`, `certain: False`, so an absence of rules and therefore open under the 2026-09-13 decision) while `www.monster.com` serves one (`state: read`, `certain: True`).** *Two different states, each guarded separately, because `robots.txt` binds a HOST and not a brand — the same shape as `inpa.gov.it` / `www.inpa.gov.it` in tranche 1.* Neither writes a **`Crawl-delay`**, so the 2 s of our own pace apply. What remains: whether `monster.com/it` serves the Italian adverts to a plain client, and borne 0 on the 403 before any browser route is considered · 2026-10-06 -->
<!-- witness-2026-10-06: none — a 774-byte refusal states nothing · 2026-10-06 -->

## Declared closed by the owner, 2026-12-14

**The owner declared Monster Italy and Monster France closed on 2026-12-14** (answer 3 of that day: «3. oui»). The reason: the redirect leads to a CV tool with no adverts. The board leaves the feasible set by this decision: no route, the browser included, and no adapter. Earlier measurements stay below as history.

## Refused in writing by the publisher

The publisher refuses automated access in the terms of ilCVperfetto, the only terms linked from the page `www.monster.it` now redirects to (`www.monster.com/it/`, a CV builder that shows no advert):

> «L’utente non potrà utilizzare, copiare, riprodurre, ripubblicare, caricare, vendere, rivendere, mostrare, pubblicare, trasmettere, distribuire, effettuare scraping, eseguire il reverse engineering o concedere in licenza i contenuti […] del Servizio senza l’autorizzazione del Fornitore»

In English: the user may not use, copy, reproduce, republish, […] scrape, reverse-engineer or license the Service's contents without the Provider's permission.

<https://www.ilcvperfetto.it/termini-di-utilizzo>, read 2026-12-12 in a tab. No sum of money is named.

Whether this board still has an object is the owner's to say (#1063); the clause is recorded because it is the only text
the site links today.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.monster-it.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273, #1063).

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

Pilot's batch of 08.12 (cd), `ab`'s rule: a connected tab, `navigate` only, with no reload, interstitial, widget or ticked box. A page served = limit 0, and the browser route counts. «Just a moment» / Turnstile / captcha = limit 2, tab abandoned. The guard was taken on the exact URL before the tab, and where the client could not read the rules, they were READ IN THE TAB first. Monster no longer runs an Italian board: `monster.it` redirects to `monster.com/it/`, a CV-builder landing page, whose job link goes to the US site. There is no Italian list to route to. Whether this card leaves the feasible set (`route: none`) or the domain (`content: out-of-domain`) was the owner's call: he decided on 2026-12-10, `route: none` (below).

## The owner's decision: « sort du faisable »

Decided by the owner on 2026-12-10 (Q26), relayed by the pilot, verbatim: « 24, 26, 28, 29, 37, 38, 43: je suis tes recommendations ». This host leaves the feasible — there is no Italian job board there any more: `monster.it` redirects to a CV-builder page with no advert (measured 2026-12-08, #1063). The decision bears on this OBJECT, not on a class; a later measurement that finds an Italian job list served here reopens it.
