# Board adapter — Robert Half France (`www.roberthalf.com/fr/fr/`): the recruitment firm's French adverts, through the list its own site renders — shipped as `roberthalffr.py`: 135 found, 135 read, 6 pages of 25

<!-- verified: 2026-12-08 -->

<!-- hosts: www.roberthalf.com, www.roberthalf.fr, roberthalf.fr -->
<!-- script: roberthalffr.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.roberthalf.com/fr/fr/conditions-utilisation · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1111): `roberthalffr.py jobs` at 13:16:33Z read 6 pages of `/fr/fr/offres-emploi?pagenumber=N`, 135 distinct adverts, 135 emitted, 0 unreadable — exactly the `found: "135"` the page's own search settings state.** Contracts: Intérim 103, CDI 28, CDD 4; published 2026-11-09 → 2026-12-08. Each card's `job-id`, title, place, worksite, contract, salary range (min, max, currency, period) and date are carried; the description is counted, never copied · 2026-12-08 -->
<!-- witness: the page's own `found` (`aemSettings.rh_job_search.initialResults`), 135 on 2026-12-08, printed beside the distinct count; `pagesize` 25 · 2026-12-08 -->
<!-- content-2026-12-08-measured: measured · (first reading of the day, before `found` was read in the page settings) **`www.roberthalf.fr` now redirects to `www.roberthalf.com/fr/fr/…`** (a tab on `/robots.txt`, 2026-12-08 13:08:01Z, landed on `roberthalf.com/fr/fr/robots.txt`, a 404 page); the CloudFront 403 of 01:32Z was the old host. **`www.roberthalf.com/robots.txt` is read: 200, 18 140 characters, `User-agent: *`**, French lines `Disallow: /fr/fr/search?param=*`, `/fr/fr/c/*`, no `Crawl-delay`; `allowed()` True, `certain: True` on `/fr/fr/offres-emploi`. **`GET /fr/fr/offres-emploi` as Claude-User: HTTP 200, 355 837 B (13:08:30Z), rendered server-side — 25 distinct adverts `/fr/fr/emploi/<place>/<title>/<id>-frfr`, a pager `?pagenumber=2`, no total stated**, no JSON-LD `JobPosting`. The declared job sitemap `roberthalf.sitemap.fr-external-job-details-sitemap.xml` answered 403 (2 394 B) · 2026-12-08 -->
<!-- witness-2026-12-08-measured: none found — no total was found in the visible page; 25 is what page 1 served · 2026-12-08 -->
<!-- content-2026-10-09: measured · **THE RULES ARE ABSENT AND THAT IS A DIFFERENT STATE FROM UNREADABLE**: `/robots.txt` answers 404, so `state: absent` and `certain: True` — the host looked and there is nothing, which the owner's decision of 13.09.2026 (#283) reads as an absence of rules and therefore an open door, **with certainty**. This is NOT the `no-rules`, `certain: False` of a file that could not be read: the two print the same verdict and only `state` separates them, which is why `state` is recorded here and not the prose. **WHAT THE ROOT SERVES**: 200, 155 784 B, md5 e441b6233213, 2026-10-09T07:26:09Z, as Claude-User — `<title>` «Cabinet de recrutement et de recherche d'emploi | Robert Half», **zero `JobPosting`**, no `__NEXT_DATA__`, and **the listing is linked four times at `/fr/fr/offres-emploi`** (beside `/fr/fr/recherche-emploi/candidature-spontanee` and `/fr/fr/recherche-emploi/alerte-emploi`). The locale appears TWICE in the path (`/fr/fr/`), which is the kind of form that a rule written on a single-segment prefix would never match. **NO COUNT IS STATED ANYWHERE in the bytes read** — no figure beside any word for offers, no `ItemList`, no `numberOfItems` — so there is no witness here that does not come from our own extraction, and consequently **no size is recorded**. No `Crawl-delay` can be written where there is no file, so the cadence is entirely ours. METHOD: guard on the exact URL in a turn distinct from the retrieval; `bin/fetch-body.py`, provenance beside the body** · 2026-10-09 -->

<!-- witness-2026-10-09: none found · the question was asked and the answer is empty: the 155 784 B read carry NO figure beside any word for offers, no JSON-LD `ItemList` and no `numberOfItems`, so there is nothing on this board that could corroborate a count of ours — which is exactly why no size is written on this card · 2026-10-09 -->
<!-- terms: forbids-automation · § 5 (f) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 5 (f):

> «utiliserait tout appareil, procédé ou mécanisme, tel que des robots, pour contrôler, récupérer, rechercher ou accéder au Site ou à quelque produit que ce soit sans l'accord exprès écrit et préalable de RHI»

In English: the user may not use any device, process or mechanism, such as robots, to monitor, retrieve, search or access the site without the prior, express and written agreement of RHI.

<https://www.roberthalf.com/fr/fr/conditions-utilisation>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.roberthalf-fr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `roberthalffr.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Measured 2026-10-09 — an absent rules file, and a listing path the root names

```
robots.txt              404   state ABSENT, certain True  <- une connaissance, pas une ignorance
                              (contre `no-rules` + certain False, qui s'imprime pareil)
  Crawl-delay                 impossible a ecrire : il n'y a pas de fichier
/ (racine)        155 784 o   title « Cabinet de recrutement et de recherche d'emploi | Robert Half »
                              0 JobPosting · AUCUN compte enonce par le site
                              liste liee 4 fois : /fr/fr/offres-emploi
                              la locale apparait DEUX fois dans le chemin
```

**Ce qui reste à établir :** ce que `/fr/fr/offres-emploi` sert, comment il pagine, et s'il existe un compte que le board énonce lui-même — **aucun n'a été trouvé dans les octets lus, donc aucune taille n'est écrite ici.**

## Measurement, 2026-12-08

The board moved: `www.roberthalf.fr` redirects to `www.roberthalf.com/fr/fr/`. On that host the rules are read (200) and open the list, and **the list is served over HTTP to the declared client** (200, 355 837 B, 25 adverts, pager `?pagenumber=2`, no stated total). The HTTP route of #1111 is therefore open again: an adapter can be built on the list. The sitemap declared for French jobs answers 403 and is not used.

## Adapter, 2026-12-08

The list states its total after all, not in the visible text but in the page's own search settings: `initialResults.data.found` (`"135"`) with `pagesize: 25` in `initialResultsPayload`. `roberthalffr.py jobs` walks `?pagenumber=N` (also given as `<link rel="next">`) until that total or a page with nothing new, and says how many it read against it. Live at 13:16:33Z: 135 of 135. The `copy` slot (the recruiter's text, with a tracking pixel) is only counted.
