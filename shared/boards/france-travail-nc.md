# Board adapter — France Travail, New Caledonia (`api.francetravail.io`, New Caledonia): the public employment service's API, asked commune by commune with the communes ITS OWN referential files under `988` — **28 offers on 2026-12-09, 26 in Nouméa, where the candidate site states «78»**; adapter `francetravail.py` (#1986)

<!-- verified: 2026-12-09 -->

<!-- hosts: api.francetravail.io, candidat.francetravail.fr -->
<!-- script: francetravail.py -->
<!-- countries: NC -->
<!-- terms-read: none-found · https://www.francetravail.fr/accueil/ · 2026-12-12 -->
<!-- content: measured · **`francetravail.py search --commune <INSEE> --distance 0` over the 33 communes the API's `referentiel communes` files under `codeDepartement: 988`, 2026-12-09 16:06:11–16:06:30Z: 28 distinct offers (7 France Travail, 21 partners), Nouméa 26, Dumbéa 1, Lifou 1; the 31 other communes answer 204, an empty result.** The candidate site's `/offres/emploi/noumea/v809` (200, 16:0xZ) shows 20 adverts on page 1 and states «78 offres - Nouméa (98800)» (ab, 15:57:40Z): 7 of the 20 are among the API's 28, 13 are not, and 3 of those 13 asked by id through the API's `ad` answer 204 «gone» · 2026-12-09 -->
<!-- witness: the candidate site's «78 offres - Nouméa» against the API's 26 for Nouméa — the API serves fewer, measured, cause not established · 2026-12-09 -->

**The API covers New Caledonia, through a filter it documents.** `referentiel departements`
does not list 988 (it stops at the five overseas départements, 971–976), so `--departement 988`
is **not** used: it would be a code the API never gave us. `referentiel communes` does file 33
communes under `codeDepartement: 988` (Nouméa is `98818`, read there, not guessed), and
`search --commune <code> --distance 0` answers for them, both origins swept as everywhere else.

**How to run it.** The adapter has no territory option. The user's search names a commune:

```
francetravail.py referentiel communes        # the 33 codes under codeDepartement 988
francetravail.py search --commune 98818 --distance 0     # Nouméa: 26 (6 + 20) on 2026-12-09
```

**The gap with the candidate site is the API's, and its cause is not established.** On the
site's page 1 for Nouméa, 13 of the 20 adverts are not in the API's answer, and the three asked
by id (`ad 9582580`, `9499820`, `9438530`) come back 204, «gone». The site shows offers that
the API does not serve. Nothing here composes a route around the API (pilot, #1986).

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the home page of France Travail, read in a tab on the same day for `france-travail.md` (the candidates' host redirects into a path its rules close). The adapter uses the agency's API, whose key comes with its own conditions, accepted by the user who asks for it. Nothing was found to quote; this is not a permission.
