# Board measurement — Pasifiki HR (`pasifikihr.com`, Solomon Islands): an HR firm in Honiara, named by the Vanuatu country page — **its own site gives a Honiara address and a +677 number, names Vanuatu nowhere, and shows no listing (the only job route is behind its login)**; filed under the Solomon Islands, not Vanuatu

<!-- verified: 2026-12-08 -->

<!-- hosts: pasifikihr.com -->
<!-- script: none -->
<!-- countries: SB -->
<!-- terms-read: forbids-automation · https://pasifikihr.com/terms/ · 2026-12-11 -->
<!-- content: indeterminate · **`https://pasifikihr.com/` 200 ×2 (47 953 B, md5 0189e6f34e15 identical), nginx; the front gives «Mbuburu Lengakiki, West Honiara, Solomon Islands» and names neither Vanuatu nor Port Vila. Its rules path answered the front page itself (`certain: False`). Re-measured 2026-12-08: Honiara and the Solomon Islands named once each, with a +677 number; Vanuatu named zero times; no listing linked, the only job route behind `/app/login/` — refiled from VU to SB** · 2026-12-08 -->
<!-- witness: none — no listing is served without a login · 2026-12-08 -->
**Found by the Vanuatu search of #1387 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
09:09–09:13 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1387; no composed
host names. *A measurement, not an adapter.*

```
GET https://pasifikihr.com/   200 ×2 — Honiara, no Vanuatu
```

## The country corrected (2026-12-08)

Re-measured 2026-12-08 02:24:55 UTC by the declared client (`bin/fetch-body.py`,
one read): `https://pasifikihr.com/` 200. Its text names **Honiara and the
Solomon Islands once each** (the firm's address, with a +677 number — the
Solomon Islands' dialling code), and **Vanuatu, Port Vila, Fiji, Papua, Tonga,
Samoa zero times**. The front links no listing: its only route towards jobs is
`/app/login/`. Its social page is named in Solomon Islands Pijin («find im
waka»). So the card is filed under **SB**, not VU — `countries:` names where the
board is, and nothing on it reaches Vanuatu. Asked by the pilot on 2026-12-08,
after the relevé of cards without an issue.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

Among the restrictions:

> «engaging in any data mining, data harvesting, data extracting or any other similar activity in relation to this Website»

A program that collects adverts is data harvesting in these words. An adapter for this board would ship off by default, like
every board refused in writing (`shared/setup.md` 5j).
