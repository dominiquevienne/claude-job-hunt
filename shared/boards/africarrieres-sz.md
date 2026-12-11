# Board adapter — Africarrières, Eswatini (`africarrieres.com` `/eswatini/`, Eswatini): the pan-African portal's Eswatini section — **«1 jobs found», 1 read, 1 emitted**; the adapter is the Djibouti card's, `africarrieres.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: africarrieres.com -->
<!-- script: africarrieres.py -->
<!-- countries: SZ -->
<!-- terms-read: no-clause · https://africarrieres.com/cgu · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1540): `africarrieres.py list --country SZ` (14:10 UTC) reads `https://africarrieres.com/eswatini/en/emplois`, «1 jobs found», 1 offer read, equal, 1 emitted — a World Health Organization «Special Service Agreement», valid through 2026-12-12. The offer's own `JobPosting.description` is a broken capture of a Taleo page, passed as served. The adapter and its Djibouti section are card africarrieres.md** · 2026-12-07 -->
<!-- witness: the list's own «1 jobs found» against the distinct offers read — equal on 2026-12-07 14:10 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1540.** Measured 14:04–14:12 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself, on BOTH sections:

```
GET https://africarrieres.com/djibouti/fr/emplois     200 — «1 offres trouvées», 1 offer link
GET https://africarrieres.com/eswatini/en/emplois     200 — «1 jobs found», 1 offer link
africarrieres.py list --country DJ   1 read, the list states 1 — equal; 1 emitted (valid through 2026-12-25)
africarrieres.py list --country SZ   1 read, the list states 1 — equal; 1 emitted (valid through 2026-12-12)
```

*What it never gives:* contacts (withheld from the text), the portal's
«Fiable» score, the comparison tool, and the sections not exercised
(`--section <country>/<lang>` reads one, undeclared). *What the board itself
serves badly:* the Eswatini offer's `JobPosting.description` is a broken
capture of a Taleo page (script and page chrome, no body) — passed as served.

## Before the adapter — the country search that found it

**Found by the Eswatini search of #1385 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:59–09:05 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1385; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('africarrieres.com', '/eswatini/en')   open, certain
GET https://africarrieres.com/eswatini/en              200 ×2 — «1 jobs in Eswatini»
```
