# Board adapter — Talent.com France (`fr.talent.com`): the aggregator's French adverts — shipped as `talentcom.py`, **617 211 distinct addresses in the 79 `view-fr` files on 2026-12-08, then each advert's JobPosting**

<!-- verified: 2026-10-09 -->

<!-- hosts: fr.talent.com, talent.com -->
<!-- script: talentcom.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://ao.talent.com/terms-of-service · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `talentcom.py discover` read the 79 `view-fr` files, 617 211 distinct `/view?id=` addresses, 01:16:02–01:18:42Z; `search --files 2 --since 2026-12-06` asked 20 adverts — 18 JobPosting read, 1 gone (404), 1 served 200 without JSON-LD (declared, exit 6), 01:18:42–01:19:27Z.** Earlier: **the path we interrogated first answers 404, and that describes THE PATH and not the host**: `GET /emploi` returned **HTTP 404 with a 299 300 B body** (2026-10-09T07:08Z, as Claude-User) — a readable body is not an answer, the code decides, and the body was NOT kept. **THE ENUMERATOR IS DECLARED AND IT IS NAMED BY USE**: the `*` group declares FOUR sitemaps — `/sitemaps/serp-fr/sitemap.xml`, `/sitemaps/salary-fr/sitemap.xml`, `/sitemaps/tax-calculator-fr/sitemap.xml`, `/sitemaps/view-fr/sitemap.xml` — and their names separate the facet family (`serp` = search result pages) from the advert family (`view`), so reading all four would over-count by construction. `view-fr/sitemap.xml` (200, 10 224 B, md5 d515a0ee6481) is an INDEX of 79 children `view-fr-<n>/sitemap.xml`; its MEDIAN child (`view-fr-40`, 200, 1 150 109 B, md5 fd426f4e7230) carries **10 000 `<loc>`, 10 000 distinct, with a `<lastmod>` on every one**, every one of the form `/view?id=<18-digit id>` — a query parameter and not a path segment, which matters for any rule written on a prefix. **THE SIZE IS NOT ESTABLISHED**: 79 × 10 000 would be an upper bound from one median file, the last child may be partial, the `serp-fr` and `salary-fr` families are deliberately left aside, and **no advert page has been opened**. THE RULES, read in a turn distinct from every retrieval: the group that applies to `claude-user` is `*`, with **no `Disallow`** and **no `Crawl-delay`** — the cadence is ours to set, an absent delay being no promise of absent limits. Each of the four sitemap URLs was guarded on its own host and path before anything was fetched. METHOD: `bin/fetch-body.py` throughout; the 404 travels as a refusal and its body was not saved** · 2026-10-09 -->

<!-- witness: 10 000 `<lastmod>` for 10 000 `<loc>` in the median `view-fr` child, so freshness is per advert; and the four sitemap families are named BY THE HOST itself (`serp`, `salary`, `tax-calculator`, `view`), which is the only reason the facet family can be set aside without reading it — the site's own naming, not our inference · 2026-10-09 -->
<!-- terms: forbids-automation · the list of prohibited uses · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of prohibited uses:

> «duplicar, reproduzir, distribuir ou divulgar qualquer parte dos Serviços em qualquer meio, incluindo, sem limitação, através de qualquer "raspagem" automatizada ou não automatizada para qualquer fim»

In English: to duplicate, reproduce, distribute or disclose any part of the Services in any medium, including, without limitation, by any automated or non-automated "scraping" for any purpose.

<https://ao.talent.com/terms-of-service>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: read on the Angolan edition of the terms; those of this country were not read.

Read on the Angolan edition (`ao.talent.com`), in Portuguese. The terms of `fr.` and `sn.` were not read: that they say the
same is expected of one company, not established.

**Off by default.** Until the user writes `boards.talent-com-fr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `talentcom.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Measured 2026-10-09 — the 404 is a fact about `/emploi`, not about the host

```
robots.txt                        2 019 o   state read, certain True
  groupe *                                  AUCUN Disallow · aucun Crawl-delay
  4 sitemaps declares                       serp-fr · salary-fr · tax-calculator-fr · view-fr
/emploi                                     HTTP 404 (corps de 299 300 o NON garde)
view-fr/sitemap.xml              10 224 o   79 <sitemap> — un index
view-fr-40/sitemap.xml        1 150 109 o   10 000 <loc> · 10 000 distinctes · 10 000 <lastmod>
                                            forme /view?id=<id a 18 chiffres>
```

**Ce qui reste à établir :** le chemin de liste réel — `/emploi` n'en est pas un —, la taille du board en comptant les 79 enfants plutôt qu'en multipliant un médian, et ce qu'une page `/view?id=` sert. *Et `serp-fr` est la famille de facettes : la lire ferait sur-compter le board, ce que son propre nom suffit à annoncer.*

## Shipped 2026-12-08 — `talentcom.py` (#1105)

**The size the 2026-10-09 measurement left open is read: 79 `view-fr` files, 617 211 distinct `/view?id=<18 digits>` addresses** (01:16:02–01:18:42Z). Only the `view` family is read; `serp-fr`, `salary-fr` and `tax-calculator-fr` are named by use and set aside.

**The `lastmod` is per advert** (65 distinct days in `view-fr-40`), so `--since` is a real filter before any advert is fetched.

**The advert** `/view?id=N` is server-rendered (CloudFront, no challenge) with a JSON-LD JobPosting: title, employer, place, region, `datePosted`, `employmentType`, `occupationalCategory` (an O*NET code). ~370 KB a page. **Sample of 20 (`--files 2 --since 2026-12-06`): 18 read, 1 gone (404), 1 served 200 with a title and no JSON-LD** — its embedded state carries a past `system_date_expired` and a later `system_date_re_found`; not interpreted, declared unreadable (exit 6).

The id lives in a query parameter: the rules are asked about `/view?id=…`. Refused for `*`: `/redirect*`, `/api/`, `/search-jobs/*`, `/ajax/*` — none is requested. No `Crawl-delay`; 2 s are ours. The description is never copied; its length is given.

