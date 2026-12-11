# Board adapter — Africarrières (`africarrieres.com`, Djibouti and Eswatini): a pan-African jobs-and-studies portal with a section per country — **`djibouti/fr` «1 offres trouvées», 1 read, 1 emitted**; the Eswatini section, exercised by the same adapter, is its own card (`africarrieres-sz.md`, one card per country instance); adapter `africarrieres.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: africarrieres.com, www.africarrieres.com -->
<!-- script: africarrieres.py -->
<!-- countries: DJ -->
<!-- terms-read: no-clause · https://africarrieres.com/cgu · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1540): each country section's list `/<country>/<lang>/emplois` states its own count above the cards; each card links an offer page carrying a full `JobPosting` (title, employer, `addressCountry`, `datePosted`, `validThrough`). `africarrieres.py list --country DJ` (14:10 UTC): «1 offres trouvées», 1 offer read, equal, 1 emitted — «Directeur Financier (H/F) – Fonds Souverain de Djibouti», AfricSearch, valid through 2026-12-25. The same adapter read `eswatini/en` the same minutes («1 jobs found», 1 read, 1 emitted). `emplois/comparer` is the comparison tool, never read. Rules 8 155 B open the sections to `*`** · 2026-12-07 -->
<!-- witness: the list's own «N offres trouvées / jobs found» against the distinct offers read — «1 distinct offer(s) read, the list states 1 — equal» for DJ on 2026-12-07 14:10 UTC · 2026-12-07 -->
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

**Found by the Djibouti search of #1369 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:46–07:47 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1369; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('africarrieres.com', '/djibouti/fr')   open, certain
GET https://africarrieres.com/djibouti/fr              200 ×2 — «1 offres d'emploi à Djibouti»
```

`countries: DJ` only — the section exercised; the other countries' sections
are unread.
