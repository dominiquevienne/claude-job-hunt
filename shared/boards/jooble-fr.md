# Board measurement — Jooble France (`fr.jooble.org`): the aggregator's French instance — **the enumerator is declared and it is two levels deep, 615 children in THREE families of which 469 are advert files**, and the listing page itself serves an `ItemList` with no `JobPosting` and no advert link at the expected pattern

<!-- verified: 2026-10-09 -->

<!-- hosts: fr.jooble.org, jooble.org -->
<!-- script: jooble.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://fr.jooble.org/info/terms · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `jooble.py discover --files 2` read 2 000 advert addresses from 2 of the 642 advert files (02:06:39Z), `search --files 1 --limit 10` 10 of 10 JobPosting (to 02:07:08Z). A SAMPLE, by construction: ~640 000 adverts at ~440 KB each, and no freshness signal in the sitemaps.** Earlier: **the declared enumerator is an INDEX OF INDEXES and its children split by family, so a count of its `<loc>` would not be a count of adverts**: `/sitemap.xml` (200, 77 635 B, md5 9f161651e6d2, 2026-10-09T07:10:19Z, as Claude-User) carries 615 `<sitemap>` children, and their file names split into THREE families — `sitemap_tree_jdp_fr_FR_<n>` 469 files, `sitemap_tree_kwserp_fr_FR_<n>` 76, `sitemap_tree_rjdp_fr_FR_<n>` 70. `jdp` reads as job detail page and `kwserp` as keyword SERP, i.e. facets; **`rjdp` is NOT identified and is named rather than guessed.** The MEDIAN child of the `jdp` family (`sitemap_tree_jdp_fr_FR_308.xml`, 200, 111 528 B, md5 d3709f01fef8) carries **1 000 `<loc>`, 1 000 distinct, with a `<lastmod>` on every one**, all of the form `/jdp/<signed 19-digit id>` — 501 with a leading minus and 499 without, which is one id space and not two. **THE SIZE OF THE BOARD IS NOT ESTABLISHED and no figure is published here**: 469 × 1 000 would be an upper bound built on one median file, the last file of each family may be partial, and **no advert page has been opened at all**. WHAT THE LISTING PAGE SERVES, measured separately: `/emploi` (200, 627 986 B, md5 8d875d0fb539) carries ONE JSON-LD `ItemList` and **zero `JobPosting`**, and the only link forms its HTML carries at the advert pattern are navigation (`/post-a-job`, `/jobseeker-reviews`) — **our extraction found no advert link in the bytes served to the declared client**, which is a statement about what this tool read and not about what the host does; the adverts are reached through the enumerator above. THE RULES, read in a turn distinct from every retrieval: the group that applies to `claude-user` is `*`, it writes **no `Disallow` at all**, declares one sitemap, and sets **no `Crawl-delay`** — and an absent delay is not an absence of a rate limit, so the cadence is ours to set. METHOD: guard taken on each exact URL, host included, before each retrieval and in a separate turn; `bin/fetch-body.py` throughout, so every body carries its provenance** · 2026-10-09 -->

<!-- witness: the enumerator dates every entry — 1 000 `<lastmod>` for 1 000 `<loc>` in the median `jdp` child, so an incremental re-walk has a real per-advert signal; there is NO count stated by the site anywhere in the bytes read, so nothing here can be checked against a figure the board publishes about itself, and that is why no size is claimed · 2026-10-09 -->
<!-- terms: forbids-automation · § 4 m) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 4 m):

> «Vous ne pouvez pas utiliser de robots d'indexation, bots, indexeurs, robots d'exploration, collecteurs ou tout autre processus automatique pour accéder à, acquérir, copier ou surveiller toute partie du Site ou tout contenu»

In English: you may not use crawlers, bots, indexers, spiders, harvesters or any other automatic process to access, acquire, copy or monitor any part of the site or any content.

<https://fr.jooble.org/info/terms>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.jooble-fr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `jooble.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Measured 2026-10-09 — the route is established, the size is not

```
robots.txt        1 653 o   state read, certain True
  groupe *                  AUCUN Disallow · aucun Crawl-delay · 1 sitemap declare
/sitemap.xml     77 635 o   615 <sitemap> — un index D'INDEX
  jdp     469              job detail page
  kwserp   76              keyword SERP — des FACETTES
  rjdp     70              NON IDENTIFIE : nomme, pas devine
jdp_308.xml     111 528 o   1 000 <loc> · 1 000 distinctes · 1 000 <lastmod>
                            forme /jdp/<id signe a 19 chiffres>
/emploi         627 986 o   1 ItemList · 0 JobPosting · aucun lien d'annonce au motif attendu
```

**Ce qui reste à établir, et c'est la réserve de l'issue :** la taille du board — il faut compter les `<loc>` des 469 fichiers `jdp` plutôt que de multiplier un médian —, la nature de la famille `rjdp`, et **ce qu'une page `/jdp/<id>` sert réellement**, qu'aucune mesure de cette fiche n'a ouverte.

## Shipped 2026-12-08 — `jooble.py` (#1104), a sample and not a sweep

**The index (`/sitemap.xml`, 90 639 B) lists 718 files: `jdp` 517, `rjdp` 125, `kwserp` 76** (469 / 70 / 76 on 2026-10-09). **`jdp` and `rjdp` are both adverts**: `/jdp/<id>` and `/rjdp/<id>` each answer 200 with a full JobPosting (~440 KB a page). **Half the ids are negative** — 1 008 of the 2 000 in the first two files (`/jdp/-<n>`); a digits-only pattern would have dropped them.

**There is no freshness signal before the advert.** Every `<lastmod>` of a file is the same value — the file's regeneration time — and so are the 718 of the index. So `jooble.py` has no `--since`: `discover --files N` (2 by default) lists advert addresses from the first N advert files, and `search --files N --limit N` (1 and 20 by default) reads each advert's JobPosting: title, employer (often «confidential»), place, region, `datePosted`, `validThrough`, `employmentType`. The description is counted, never copied.

**The facets are not read.** The `kwserp` pages (`/emploi-<keyword>`) link their offers to `/away/…` and `/desc/…`, and the rules refuse both to everyone (`Disallow: /away/`, `/desc/`, read 2026-12-08). A keyword search there would go only where the host has closed.

**Run 2026-12-08: `discover --files 2` 2 000 of 2 000 (02:06:39Z); `search --files 1 --limit 10` 10 of 10, to 02:07:08Z.** No `Crawl-delay` is written; 2 s are ours.

