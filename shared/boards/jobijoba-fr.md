# Board adapter — Jobijoba France (`www.jobijoba.com`): the aggregator's French instance — shipped as `jobijoba.py`, a SEARCH on `/fr/query/`, **the one path the group naming `Claude-User` opens (`Allow: /fr/query/`, read 2026-12-08 — the 2026-10-09 verdict «`Disallow: /fr/query/` for us» is CORRECTED below)**

<!-- verified: 2026-10-09 -->

<!-- hosts: www.jobijoba.com, jobijoba.com -->
<!-- script: jobijoba.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.jobijoba.com/fr/cgu · 2026-12-10 -->
<!-- content: measured · **2026-12-08 — VERDICT CORRECTED: the group that names `ClaudeBot` and `Claude-User` carries `Allow: /fr/query/` and nothing else (884 B, md5 `422073d59d0f`); `Disallow: /fr/query/` is in the `*` group. Bound 1 does NOT apply to `/fr/query/` for this project. `jobijoba.py search --what Infirmier --pages 3` read 90 of 90 cards (02:02:00–02:02:06Z); `--what comptable --where Bordeaux --pages 2` 60 of 60 (02:02:34–02:02:37Z).** The reading of 2026-10-09 follows, kept as it was written: **884 BYTES OF RULES THAT NAME ONE OF THIS PROJECT'S OWN TOKENS AND WRITE A REFUSAL FOR IT**: the group that applies is `claude-user` itself — not `*` — and it carries exactly 1 rule, **`Disallow: /fr/query/`** (`state: read`, `certain: True`, read in a turn distinct from every retrieval), and **no `Crawl-delay` anywhere in the file**, so the cadence is ours to set and an absent delay is no promise of absent limits. **THE SCOPE IS THE PATH AND NOTHING WIDER**: a `Disallow` that targets our path is borne 1 and binds EVERY route, the browser included, **on that path**; it is not a verdict on the board, and a closure verdict belongs to the owner (§2 sexies). *`/fr/query/` is, in all likelihood, where the result pages live — but this tool has not exercised it and cannot, so the inference is named as one.* WHAT `/fr/emploi` SERVES, measured: 200, 79 799 B, md5 cf71eb4770f3, 2026-10-09T07:08:31Z, as Claude-User — `<title>` «Toutes les offres d'emploi par métiers ou entreprises», `<h1>` «Vos offres d'emploi en temps réel», **zero `JobPosting`**, and the link forms its HTML carries are category directories (`/fr/offres-d-emploi-par-metier`, `/fr/offres-d-emploi-par-societe`, `/fr/interim`) plus the signed-in paths. So the path is a DIRECTORY and our extraction found no advert link in it — a statement about what this tool read. **A COUNT THE SITE STATES ABOUT ITSELF, AND IT IS NOT A FRENCH FIGURE**: the page prints «2 492 840 offres», which is the aggregator's own total **across every country it serves**; it bounds nothing on this page and is recorded here only so that nobody later reads it as a count of French adverts. NO SITEMAP IS DECLARED by the rules, so there is no index to follow. METHOD: guard on the exact URL before the retrieval and in a separate turn; `bin/fetch-body.py`, provenance beside the body** · 2026-10-09 -->

<!-- witness: the only figure read is the one the site states about ITSELF — «2 492 840 offres», all countries — and it is deliberately NOT used as a bound; there is no per-country count in the bytes read, and no enumerator at all, so nothing here can be checked against anything the board publishes about France · 2026-10-09 -->
<!-- terms: forbids-automation · § 8.2 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 8.2:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le Contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite, à moins que HELLOWORK n’ait conclu une convention de licence écrite…»

In English: using automated systems or software to extract data from the site (screen scraping, web scraping), for any purpose, commercial or not, is strictly forbidden, unless HELLOWORK has signed a written licence.

<https://www.jobijoba.com/fr/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The same clause is in the terms of Hellowork, of the same publisher (`hellowork.md`).

**Off by default.** Until the user writes `boards.jobijoba-fr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `jobijoba.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Measured 2026-10-09 — it names us, and the refusal has a scope

```
robots.txt          884 o   state read, certain True
  groupe applique           **claude-user** — nous sommes NOMMES
  sa seule regle            Disallow: /fr/query/      <- borne 1 SUR CE CHEMIN   [CORRIGE 2026-12-08 : le groupe qui nous nomme porte `Allow: /fr/query/` ; le `Disallow` est celui de `*`]
  Crawl-delay              AUCUN — l'allure est la notre
  sitemaps declares         aucun
/fr/emploi       79 799 o   title « Toutes les offres d'emploi par metiers ou entreprises »
                            h1    « Vos offres d'emploi en temps reel »
                            0 JobPosting · liens de CATEGORIES, pas d'annonces
                            « 2 492 840 offres » — annonce par le site, TOUS PAYS
```

**Ce qui reste à établir, et la réserve est double :** par quel chemin autre que `/fr/query/` une liste d'annonces serait atteignable — s'il en existe un —, et ce qu'une page d'annonce sert. **Le refus écrit porte sur `/fr/query/` et sur rien de plus large :** dire « cet hôte est fermé » dépasserait ce qui est mesuré, et ce verdict-là appartient au propriétaire.

## Corrected and shipped 2026-12-08 — `jobijoba.py` (#1106)

**The bound-1 verdict of 2026-10-09 is withdrawn.** The rules read 2026-12-08 (884 B, md5 `422073d59d0f`, as Claude-User) name `ClaudeBot` and `Claude-User` in one group whose only line is **`Allow: /fr/query/`**; `Disallow: /fr/query/` belongs to `User-agent: *`, with `/fr/redirect/`, `/fr/rss`, `/fr/formation/`, `/fr/sea/`. `_robots.allowed` answers `True`, group `claude-user`. **Whether the file changed since 2026-10-09 or the earlier reading took the `*` line for ours is not established**: no copy and no md5 of the 2026-10-09 rules was kept (the `cf71eb4…` above is `/fr/emploi`'s).

**What the adapter reads, and what it does not.** `/fr/query/` and its own pager, nothing the `*` group closes. Each offer links `/fr/redirect/offer/<editor>/<hash>` (the partner's site, through a redirect `*` refuses) or `/fr/annonce/<editor>/<hash>` (hosted by Jobijoba, 2 of 30 on one page); both are carried as `url` for a person to open, neither is fetched.

**A search, not a sweep.** «Filtrer parmi **2 894 978** offres d'emploi» (2026-12-08), thirty a page. `search --what/--where/--where-type` uses the field names the page's own links spell, and reads `--pages` (3 by default).

**The pager does not take the query's fields, and a first build read the wrong pages.** The «Voir les 30 offres suivantes» button calls `GET /fr/ajax_pagination` with `getFormData()` — `whats`/`whatUrls` (JSON of the search tags by type), `where`, `where_type`, `perimeter`, `period`, `contract_type`, `remote_work_type` — plus `page`, `editor_id`, `clean`, `category` from its `data-*`. Sent `what=Infirmier`, it answered the unfiltered page 2, all 30 ids of it. The tags are now read from the page's own seed (`tagsinput("add", {libelle, url, type})`): **pages 2 and 3 of «Infirmier» are 30 of 30 infirmier offers**. The period, contract and remote filters are not offered — their pager values were not established.

Each card: title, place, contract, employer, trade, salary as written, remote work, the date as written («26 octobre», «Il y a 10 h» — no year), sponsored. The teaser is never copied. No `Crawl-delay` is written; 2 s are ours.

