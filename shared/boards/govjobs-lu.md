# Board adapter — GovJobs (`govjobs.public.lu`, Luxembourg): the State's own recruitment portal, State and municipal posts, read through its own search on `?b=` — the one query its rules re-open — **259 posts emitted, and the board states 259**; adapter `govjobs_lu.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: govjobs.public.lu -->
<!-- script: govjobs_lu.py -->
<!-- countries: LU -->
<!-- terms-read: none-found · https://govjobs.public.lu/fr.html · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1438): the site search asked with no query, `/fr/rechercher-parmi-offres-emploi.html`, lists every open post, 20 a page on `?b=0`, `?b=20` … `?b=240` (19 items; `?b=260` none), and states «259 résultat(s) trouvé(s)», equal to the root's «Nous avons 259 offres d'emploi» (242 at 05:59 UTC). The rules refuse `/*?*` to everyone and re-open exactly `/*?b=*`: the pager is allowed, certain, and every filter (`?r=`, `?q=`) refused. `govjobs_lu.py list` walked 13 pages at 11:16 UTC: 259 items, 259 distinct ids, equal — 190 State posts, 62 municipal (the first run emitted 252 and said «7 short»: seven URLs end without a number, keyed since by their last segment). Each item: title, ministry, administration or commune, deadline, pay group, task, number of posts, contract, nationality, study level, category, status. `ad` adds the place and the main text; a named person with an e-mail and a telephone sits in the side box «Plus d'informations sur la fonction ?», never read. The open-posts page carries no advert because it is an index of two sub-pages** · 2026-12-07 -->
<!-- witness: the search's own «n résultat(s) trouvé(s)», read by `govjobs_lu.py` on page one and printed beside the distinct ids — «259 emitted, the board states 259 — equal» on 2026-12-07 11:16 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1438.** Measured 11:13–11:17 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
_robots.allowed('govjobs.public.lu', '/fr/rechercher-parmi-offres-emploi.html?b=20')   open, certain — `Allow: /*?b=*` over `Disallow: /*?*`
_robots.allowed('govjobs.public.lu', '/fr/postuler/postes-ouverts/postes-vacants.html?r=x')   refused — `Disallow: /*?r=*`
GET https://govjobs.public.lu/fr/rechercher-parmi-offres-emploi.html          200 — 20 items, «259 résultat(s) trouvé(s)»
GET https://govjobs.public.lu/fr/rechercher-parmi-offres-emploi.html?b=240    200 — 19 items, no pagination-next
GET https://govjobs.public.lu/fr/rechercher-parmi-offres-emploi.html?b=260    200 — 0 items
GET …/postes-vacants/employes/2026/B1/Novembre/20261123-gestionnaireadministratifagrme-540775.html   200 — the card, the text, a contact in <aside>
govjobs_lu.py list   259 item(s) over 13 page(s); 259 distinct id(s) — 259 emitted, the board states 259 — equal
```

*What it never gives:* the contact person. The side box that names them,
with an e-mail and a telephone, is outside what the adapter reads, and the
main text still passes the contact scrub. Applications go through MyGuichet.

## Before the adapter — the measurement of the page's named host

**Found on the Luxembourg page itself — a host it named that the #1379 search
had not measured — measured 2026-12-07 05:59 UTC by the declared client, the
guard on the exact path first, `bin/fetch-body.py`, two reads.** *A
measurement, not an adapter.*

```
_robots.allowed('govjobs.public.lu', '/')   open, certain
GET https://govjobs.public.lu/                           200 ×2 via /fr.html — «242 offres d'emploi»
GET https://govjobs.public.lu/fr/postuler/postes-ouverts.html   200 ×2 — no advert in the markup
```

*Not the same board as ADEM's even though both live under `public.lu`*: one
is the State as employer, the other the employment service for every employer.
