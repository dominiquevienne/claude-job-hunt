# Board adapter — Africarrières, Mauritania (`africarrieres.com` `/mauritania/`, Mauritania): the pan-African portal's Mauritania section — **«2» stated, 2 read, 2 emitted on 2026-12-09**; the adapter is the Djibouti card's, `africarrieres.py`

<!-- verified: 2026-12-09 -->

<!-- hosts: africarrieres.com -->
<!-- script: africarrieres.py -->
<!-- countries: MR -->
<!-- terms-read: no-clause · https://africarrieres.com/cgu · 2026-12-10 -->
<!-- content: measured · **`africarrieres.py list --country MR` reads `https://africarrieres.com/mauritania/en/emplois` (2026-12-09 14:01:04–14:01:06Z, exit 0): the list states 2, 2 distinct offers read, equal, 2 emitted, 0 closed.** Valid through 2026-12-25 and 2027-01-04. · 2026-12-09 -->
<!-- witness: the list's own «N jobs found» against the distinct offers read — equal on 2026-12-09 14:01:06Z · 2026-12-09 -->

**Shipped 2026-12-09 on the pilot's lead** (ab's 1-adapter level for Mauritania). The section
was not composed. The portal's root (`https://africarrieres.com/`, 200, 229 731 B, 14:00:53Z)
links `https://africarrieres.com/mauritania/en`. The rules allow `/mauritania/en` and
`/mauritania/en/emplois` (certain, no `Crawl-delay`), and no challenge is served.

```
GET https://africarrieres.com/                         200 — links /mauritania/en
africarrieres.py list --section mauritania/en          2 read, the list states 2 — equal; 2 emitted
```

The two offers: a consultancy for value chains in Mauritania (valid through 2027-01-04) and
«Directeur Général - AGF West Africa» (valid through 2026-12-25). Their `JobPosting` writes no
`addressLocality`, so `location` is null. As on the Djibouti and Eswatini cards, the
description is scrubbed of e-mail and telephone.

**Eritrea is NOT declared.** The root links only `/eritrea/en/tarifs`. ab read «0 jobs found»
on the Eritrea list, which is a zero, not a route (the pilot, 2026-12-09).
