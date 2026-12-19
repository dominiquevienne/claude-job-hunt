# Board adapter — ANPE Togo (`anpetogo.org`, Togo, #2516): the Agence nationale pour l'emploi's public list of offers, each page carrying a `JobPosting`; `anpetogo.py` reads the list's pages and each offer, and emits those whose deadline is not past

<!-- verified: 2026-12-19 -->

<!-- hosts: anpetogo.org -->
<!-- script: anpetogo.py -->
<!-- countries: TG -->
<!-- terms-read: personal-use · https://anpetogo.org/p/mentions-legales · 2026-12-19 -->
<!-- content: measured · `robots.txt` (15:22:26Z, 190 B): `*` with `Allow: /`, refusing `/admin/`, `/api/`, `/recherche`, `/*?q=`, `/*?*q=`, `/espace-candidat/`, `/espace-employeur/`; `/offres`, `/offres?page=2` and `/offres/<slug>` permitted with `certain: True`; no `Crawl-delay`, so the 2 s are ours. `/offres` (15:22:51Z): «16 offres disponibles», 12 linked, and `/offres?page=2` (15:23:12Z) 4 more with no page 3. `/offres/un-01-magasinier-h-f` (15:23:02Z): one `JobPosting` with `identifier.value`, `datePosted`, `validThrough`, `hiringOrganization`, `addressCountry`. **Live run 15:24:33Z: 16 emitted, exit 0**, 0 past, 5 with no `validThrough`, 2 with `addressCountry: "XX"` · 2026-12-19 -->
<!-- witness: «16 offres disponibles» on `/offres`, and the run emitted 16 · 2026-12-19 -->

**Found by the pilote's coverage of countries with three adapters** (2026-12-19). ANPE Togo is
the public employment agency (decree 2008-069/PR). The press and the job ads relayed by other
boards send readers to `www.anpetogo.org` for its offers.

## What the script reads

`/offres`, then `/offres?page=N` for as long as the page links the next one (at most 10 pages),
then each offer's page. Two list pages and sixteen offer pages on 2026-12-19, 2 s apart.

- **Each `JobPosting` becomes one record:** the title, the employer (`hiringOrganization`),
  `posted` from `datePosted`, `closes` from `validThrough`, and the country from
  `addressCountry`. An offer whose `validThrough` is before today (UTC, Togo's time all year) is
  not emitted. The description is never carried.
- **`url`** is the `anpetogo.org` page that was read. The `JobPosting`'s own `url` and the page's
  canonical name `anpetogo.net`, which this adapter never requests.
- **The ledger id** is `identifier.value`, or the slug when that is not a plain token.
- **Partial runs (exit 6):** the page cap reached with a next page still linked, a list or offer
  page that does not answer 200, or an offer page with no readable `JobPosting`. A list page with
  no offer at all is a misreading.

**What to know about the fields.** Five offers of 16 had no `validThrough` on 2026-12-19. They
were posted in August and September 2026 and are still listed, so they are emitted with
`closes: null`, and the summary line counts them. `addressCountry` is the site's own field: it
said «TG» for a post in Vienna, and «XX» for two UN posts. «XX» is a placeholder and is never
passed on.

## Terms of use

*Read 2026-12-19 for #2273,* on `/p/mentions-legales`: «Toute reproduction à des fins
commerciales est interdite sans autorisation. Les contenus peuvent être cités à des fins
d'information, avec mention de la source.» No clause names automated access. The result is
`personal-use`: a user reads for their own search, and every record names its source.
