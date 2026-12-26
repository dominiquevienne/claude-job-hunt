# Board adapter — Taf4All, Congo-Brazzaville (`www.taf4all.fr/emploi/congo-brazzaville`, #2947): a pan-African aggregator whose country list ships its jobs in `__NEXT_DATA__`; `taf4all.py` reads every page the list links

<!-- verified: 2026-12-26 -->

<!-- hosts: www.taf4all.fr -->
<!-- script: taf4all.py -->
<!-- countries: CG -->
<!-- terms-read: no-clause · https://www.taf4all.fr/mentions-legales · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:19:40Z, 2 354 B): `*` with `Allow: /`, refusing `/api/` (but `/api/sitemap`) and `/*?mode=test`, and a comment of 2026-10-09 welcoming AI and search robots; `Crawl-delay: 10` only in the SemrushBot and AhrefsBot groups, so the 2 s are ours; `/emploi/congo-brazzaville` permitted with `certain: True`. `/emploi` (2026-12-26 02:16:50Z, 60 357 B, md5 0d3613f0346a): an index of 27 countries with counts, Congo-Brazzaville 331. `/emploi/congo-brazzaville` (02:17:10Z, 307 496 B, md5 e9f64b5761df): `pageProps.total` 349, `nbPages` 4, 100 jobs, all in Congo-Brazzaville, all linked as `/offre/<id>-<slug>`, all with a company and an `expires_at`; published 2026-12-15 to 12-24; `?page=2` to `?page=4` linked. **No adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the index said 331 for the country at 02:16:50Z and the country page 349 at 02:17:10Z: two counters that disagree by 18, so neither is a total to meet exactly · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Republic of the Congo named
it «à construire», with no card and no issue. **Taf4All is an aggregator**: its legal notice says
the offers «sont agrégées depuis des sources tierces (sites d'emploi publics, flux RSS, APIs
partenaires)», and every job carries `scraped_at`. Every record says `aggregated: true`; the
original source is not named on the list. The site covers 27 African countries; only
Congo-Brazzaville is read, so only CG is declared.

## What the script reads

`/emploi/congo-brazzaville`, then `?page=N` for as long as the page links the next one (at most
10 pages; 4 at 100 a page on 2026-12-26), 2 s apart.

- **Each job of `__NEXT_DATA__` becomes one record:** the title, the company (`employer`), the
  city, `posted` from `published_at` and `closes` from `expires_at` (UTC dates).
- **`url`** is the page's own link `/offre/<id>-<slug>`, and the ledger id is the number.
- A job whose `expires_at` is before now is not emitted, and the summary counts it. No
  description is carried. An e-mail address or a telephone number in a title is withheld and
  declared.
- **Partial runs (exit 6):** the page cap reached with a next page still linked, a later page
  that does not answer 200 or carries no job, a job with no title or no link on the page, or a
  walk ending more than one page (100) short of `total`. A first page with no job is a
  misreading.

## Terms of use

*Read 2026-12-25 17:17:30Z* on `/mentions-legales` (no separate CGU found): «Toute
reproduction, représentation, modification, publication, adaptation de tout ou partie des
éléments du site … est interdite, sauf autorisation écrite préalable de Taf4All», and the
offers «restent la propriété intellectuelle de» their sources. No clause names automated access,
and `robots.txt` welcomes AI robots in a comment. The result is `no-clause`: a user reads for
their own search, and every record names its source and says it is aggregated.
