# Board measurement — GovJobs (`govjobs.public.lu`, Luxembourg): the State's own recruitment portal — ministries, administrations, posts abroad, internal mobility — **«Nous avons 242 offres d'emploi» stated at the root**; the open-posts page carries no advert in its markup, and the rules refuse `/*?*` to everyone (the same template as `adem-lu.md`); no adapter yet

<!-- verified: 2026-12-07 -->

<!-- hosts: govjobs.public.lu -->
<!-- script: none -->
<!-- countries: LU -->
<!-- content: measured · **`https://govjobs.public.lu/` redirects to `/fr.html`, 200 ×2 (45 031 / 45 017 B, md5 426a967c5774 / ca09339a0edf), «GovJobs - Luxembourg», the CTIE's AEM design (`/etc.clientlibs/settings/wcm/designs/ctie/govjobs/`); menu «Postes ouverts», «Postes à l'étranger», «Mobilité interne», «Jobs et stages pour élèves et étudiants». `/fr/postuler/postes-ouverts.html` 200 ×2 (35 046 B, md5 214d646be68e identical) — no advert in the markup, the list is drawn by the site's client script. The rules file is the `public.lu` template: eight named crawlers refused, and `*` refused `Disallow: /*?*` with `/*?b=*` re-opened — a query-string data route would be refused as ADEM's is** · 2026-12-07 -->
<!-- witness: the root states «Nous avons 242 offres d'emploi» · 2026-12-07 -->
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
