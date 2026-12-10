# Board adapter — ProfessionnalLink (`professionnallink.com`, Burkina Faso and Niger): a West African board of offers and CVs whose centre of gravity is Burkina Faso — **Burkina Faso 89 open of 91 read in 30 days, Niger 0 open** (its newest closed 30-11-2026); the CVs are never read; adapter `professionnallink.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: professionnallink.com -->
<!-- script: professionnallink.py -->
<!-- countries: BF NE -->
<!-- terms-read: none-found · https://professionnallink.com/ · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1573): one page per country, `/emplois/emploi-<country>/`, ten cards a page, newest first, `?page=N`; each card carries title, employer, country, city, level, sector, «Limite» and «Publiée le». The page's «Offres disponibles» counts every period — 10178 for Burkina Faso, 484 for Niger — an archive count. `professionnallink.py list --country BF` (14:38 UTC): 91 cards published in the last 30 days over 10 pages, 89 open emitted, 2 closed. `--country NE`: 1 card in the window, 0 open — the newest, a World Food Programme post published 24-11-2026, closed 30-11-2026. The front's «41 Offres disponibles» is a third figure, not used. The «Demandes» (CVs) are never read; the adapter's own gate refuses their paths. Rules open (`/administration/`, `/parametre/`, `/affiliation/…` refused)** · 2026-12-07 -->
<!-- witness: the open offers against the cards read in the window, each by its own «Limite» — BF 89 of 91, NE 0 of 1 on 2026-12-07 14:38 UTC; the stated archive count printed beside, uncompared · 2026-12-07 -->
**Shipped 2026-12-07 for #1573.** Measured 13:58–14:40 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself. The issue's premise —
a Nigerien board — did not hold on the object: the board is Burkinabe in
practice, with a long tail of other countries (Italy on the list's first
page). Built as a two-country adapter on the owner's rule that every board
identified gets its adapter (03.09), with both countries exercised:

```
GET /recherche-des-offres-d-emplois-du-jour/   200 — «Offres disponibles 22722», every country, every period
GET /emplois/emploi-burkina-faso/              200 — «10178», page 1: 10 cards published 06-12-2026, 10 open
GET /emplois/emploi-niger/                     200 — «484», newest published 24-11-2026, closed 30-11-2026
professionnallink.py list --country BF   91 in 30 days over 10 pages — 89 open emitted, 2 closed
professionnallink.py list --country NE   1 in 30 days — 0 open; the newest card's dates printed
```

*What it never gives:* the CVs («Demandes», profile search — refused by the
adapter's own gate), the offer pages, contacts, and the offers published
before the window and still open (`--window-days` widens it).

## Before the adapter — the country search that found it

**Found by the Niger search of #1382 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:42–08:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1382; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('professionnallink.com', '/')   open, certain
GET https://professionnallink.com/              200 ×2 — «39 Offres disponibles»
```

The «Demandes» are candidates' CVs: an adapter reads offers only.
