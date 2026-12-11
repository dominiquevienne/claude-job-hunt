# Board adapter — Manfred (`www.getmanfred.com`, Spain): tech and product, salaries shown on the offers — shipped as `manfred.py`; the sweep reads each offer's OWN status and emits only `ACTIVE` ones, because the declared sitemap was an archive on 2026-10-02 (1 661 entries over six years) and held 24 live offers on 2026-12-07

<!-- verified: 2026-12-07 -->

<!-- hosts: www.getmanfred.com -->
<!-- script: manfred.py -->
<!-- host-forms: www.getmanfred.com -->
<!-- host-forms-basis: read — `manfred.py:BASE`, a single literal; the sitemap's own `<loc>` are all on `www.` · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.getmanfred.com/terminos-de-uso · 2026-12-11 -->
<!-- content: measured · 24 offers in the declared `sitemap-offers.xml`, all 24 read with `status: ACTIVE`, all 24 with a salary in `JobPosting.baseSalary` (YEAR, €), read by `manfred.py jobs` 22:07–22:08Z; on 2026-10-02 the same sitemap held 1 661 entries over six years, so the sweep decides by each offer's own status, never by the sitemap · 2026-12-07 -->

<!-- witness: none — this site states no running total anywhere measured; 24 is the sitemap's count, each offer's status read on its own page · 2026-12-07 -->

## Shipped 2026-12-07 — `manfred.py`, and the sitemap had been pruned

```
manfred.py sitemap [--limit N]   addresses from the declared sitemap — never a status
manfred.py jobs    [--limit N]   each offer read; emitted only when `status == ACTIVE`
manfred.py ad      --url <URL>   one offer, with its status
```

**The question this card left open is answered on the page itself.** Every offer carries
`__NEXT_DATA__` → `props.pageProps.offer`, with `status` (`ACTIVE` on every offer read) and
`active: true`. `jobs` emits an offer only when its status is `ACTIVE`, names every other status
on stderr, and counts a page without that object as unreadable — never as closed.

**And the sitemap no longer looks like the 2026-10-02 reading below**: on 2026-12-07 it held **24**
`<loc>`, every `lastmod` in 2026. All 24 read `ACTIVE`. *The site pruned its index; the adapter
does not rely on that, because the next reading may be an archive again.*

```
2026-12-07 22:07–22:08Z   manfred.py jobs
sitemap-offers.xml        24 <loc>, 24 distinct offers
status                    ACTIVE 24 · other 0 · gone 0 · unreadable 0
salary (baseSalary)       24 of 24 stated, unitText YEAR, currency €
cities                    from `locationsSummary` — the JobPosting's `addressLocality` was EMPTY
                          on the offers measured, which are `jobLocationType: TELECOMMUTE`
```

**The salary was verified, not presumed**: `JobPosting.baseSalary` carries `minValue`, `maxValue`
and `unitText`. An offer without one says `salary_stated: false`. **The recruiters' contacts are
never carried**; the description is counted, not copied.

## Measured 2026-10-02 — the enumerator is declared, and it is an ARCHIVE as much as an index

```
robots.txt              183 o   groupe *, Disallow VIDE, Allow: /, aucun agent d'IA nomme
                                declare sitemap.xml ET sitemap-offers.xml
sitemap-offers.xml  286 142 o   1 661 <loc>, /ofertas-empleo/<id>/<slug>, ids 12 a 8496
lastmod                 2021  54 · 2022 296 · 2023 413 · 2024 372 · 2025 290 · 2026 236
                        >= 2026-07  96      >= 2026-09  44      2026-10  9
```

**Found by the Spain pass of #949** — the country page carried this host as «&nbsp;à construire&nbsp;» with
the note «&nbsp;la cible la plus propre de cette page&nbsp;: un board qui publie son propre index
d'annonces n'a besoin d'aucune rétro-ingénierie&nbsp;». **That is confirmed on the rules and on the
enumerator, and qualified on the count.**

### 1 661 is the sitemap's extent, not the board's inventory

*The page's note was right that no reverse-engineering is needed. It did not say how far back the
index goes.* **Six years, and only 96 entries touched in the last three months.** A walk that
emitted all 1 661 as current openings would publish mostly offers closed years ago —
**the `kibriseleman` hazard (#721), but harder here: there the stale index was DISJOINT from the
live list and its ids stopped below theirs, so the two populations separated cleanly. Here they
are INTERLEAVED in one file under one URL shape.**

> **And `lastmod` cannot settle it.** *It records when a page last changed, not whether the offer
> is open* — so it is a proxy for freshness and never a status. **The discriminant has to come from
> the offer page itself**, and establishing that is the adapter's first line.

### What the adapter would do, and the one thing it must establish first

```
route   : http — sitemap-offers.xml is DECLARED, so discovery costs one request
          rules fully open, no agent named, no Crawl-delay -> 2 s are OURS
FIRST   : how an offer page states its own STATUS (open / closed / filled). Until that is
          measured, no count of live offers can be emitted and none is claimed here.
then    : the offer (title, employer, city, date) and — the reason this board matters —
          THE SALARY, which the country page notes is «la donnée qui manque partout
          ailleurs en Espagne». To be verified on the page, not assumed from the claim.
NEVER   : the recruiters' contacts.
```

*Volume is low and quality high: this is tech and product, Madrid and Barcelona, with named
employers.* **It does not replace a generalist — Spain's first board refuses our agents in
writing (InfoJobs) — and it is not a substitute for the seventeen regional public services.**

**Measured 2026-10-02 by the declared client, the guard on each exact path first,
`bin/fetch-body.py`, provenance beside every body.** *A measurement, not an adapter — and the
count above is the enumerator's, never the market's.*

```
_robots.verdict('www.getmanfred.com')  state: read, certain: True, group '*',
                                       disallow: [], allow: ['/'], delay: None,
                                       sitemaps: [sitemap.xml, sitemap-offers.xml]
GET /sitemap-offers.xml                200, 1 661 <loc>
```

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

§ 6.3:

> «En ningún caso este Contenido podrá ser utilizado, reproducido, copiado o transmitido en forma alguna sin el previo consentimiento expreso y por escrito de MANFRED.»

In English: the content may not be used, reproduced, copied or transmitted in any form without prior written consent. No robot is
named. **The reading applied:** it protects the site's content against reuse; one person reads public adverts to apply.
