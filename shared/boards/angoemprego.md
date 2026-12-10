# Board adapter — Ango Emprego (Angola)

<!-- verified: 2026-09-07 -->

<!-- hosts: angoemprego.com -->
<!-- host-forms: angoemprego.com -->
<!-- host-forms-basis: read — `angoemprego.py:BASE`, a single literal; no tenant and no second host · 2026-09-07 -->
<!-- script: angoemprego.py -->
<!-- countries: AO -->
<!-- terms-read: forbids-automation · https://angoemprego.com/termos-condicoes-e-privacidade/ · 2026-12-10 -->
<!-- content: measured · 1 434 advertisements across two named `job_listing` sitemaps, all distinct, all under `/vagas/`; 1 085 dated 2026-07-29…09-07 and 349 in a 2020 block, with nothing between · 2026-09-07 -->
<!-- witness: none found — the site states no total; the country page's 1 451 of 2026-09-04 is an earlier reading of the same files, not a second source · 2026-09-07 -->
<!-- terms: forbids-automation · the list of what is forbidden on the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of what is forbidden on the site:

> «Acessar ou de outra forma interagir com o nosso website utilizando um robot (bot), spider ou outros meios automatizados, excepto para o propósito de pesquisa ou indexação de motores de busca.»

In English: accessing or otherwise interacting with the site using a robot (bot), spider or other automated means, except for search-engine search or indexing.

<https://angoemprego.com/termos-condicoes-e-privacidade/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.angoemprego.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `angoemprego.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**The smallest archive of the three Angolan boards and the largest flow.**
`jobartis.com` holds 40 882 advertisements and published 216 since 1 August;
this one holds 1 434 and published 924. **That inversion is why it was built
second and the largest was built last.**

**Corrected 2026-09-07: 38 547 -> 40 882.** *That figure counted the `/emprego-<slug>` form alone; the board serves 2 294 more under a bare `/<slug>`, and they are advertisements — see `jobartis.md`, which was built from the same sitemap.* **The flow moved too, 202 -> 216, and that is not a correction**: both were right on their days, two days apart. *One number changed because it had been measured wrongly and the other because the board grew, and nothing in either number says which.*

## The advertisements are in their own files, and the files are named

```
job_listing-sitemap.xml    1 000 <loc>
job_listing-sitemap2.xml     434 <loc>
                           -----
                           1 434, all distinct, all under /vagas/
post-sitemap1..8.xml       NOT read — blog posts
job_listing_region · job_listing_tag · category · misc   NOT read
```

**A `job_listing*` wildcard would be one keystroke and would also sweep
`job_listing_region` and `job_listing_tag`, which are taxonomies.** *A sibling
file is not the same kind of thing as its neighbour*, and this repository has
swept 15 940 tenders into a job count that way once.

## Two blocks, and six years of nothing between them

```
2020   349 advertisements ·  9 dates · 2020-10-15 … 2020-11-23
                                       226 on one day — 65 % of the block
       ——— nothing at all between 2020-11-23 and 2026-07-29 ———
2026 1 085 advertisements · 35 dates · 2026-07-29 … 2026-09-07
                                       busiest 96 — 8.8 % of the block
                                       median 30 a day
```

**The busiest-day check fired first at 15.8 % of the whole file** — the
instrument written the same afternoon in `shared/plausible-and-false.md` after
`jobartis` was found carrying 18 % in one 2018 import.

**Reading the distribution said what it was: a launch block of 2020, not a
defect in the current flow.** *The check flags; it does not conclude.* **So
`--since` is what makes this board usable**, and the default listing carries
both blocks with their dates so the gap stays visible rather than being
averaged away.

## A suspicion checked and refuted

**44 distinct dates for 1 434 advertisements, and not one day carrying a
single advertisement.** *That is what a regeneration stamp looks like* —
`myjobsfiji.com` gave *every* entry in its sitemap one `lastmod`, and a
freshness count taken from it would have counted one afternoon's rebuild. *The
count of that sitemap belongs to `myjobsfiji.md`, which dates it and separates
its advertisements from its other URLs; it is not repeated here.*

```
lastmod 2026-08-18 · datePosted 2026-08-18     4 of 4 sampled
lastmod 2026-08-26 · datePosted 2026-08-26
lastmod 2026-08-20 · datePosted 2026-08-20
lastmod 2026-08-18 · datePosted 2026-08-18
```

**It is not a stamp: the sitemap's date is the advertisement's own.** *A
suspicion checked and refuted is worth as much as one confirmed* — and it is
why `--since` can be trusted here.

## Three shapes that differ from the Angolan neighbour, and each is a decision

**`jobLocation.address` is a bare string** — `"Luanda"` — where
`angolaemprego` writes a `PostalAddress` object. A reader that knows only the
object form returns `None` on every advertisement, **and `None` reads as *this
board states no place***, which is false.

**`identifier.value` is not an identifier**: it holds
`https://angoemprego.com/?post_type=job_listing&#038;p=…`, a query URL escaped
twice. The `ledger_id` is built from the slug, which is the board's own, is in
the URL, and is stable.

**`baseSalary` is present and is not emitted**: `currency: USD` with an empty
`value`, on a board in a country whose currency is the kwanza. *The same shape
as `négociable XPF` on `burundijobs`.* **A field present and wrong is worse
than one absent.**

## What remains

**`jobartis.com` was built on 2026-09-07 and its 40 882 are an archive**, not a market — 18.5 % of the file carries one 2018 date. *This card said «unbuilt» and «38 547»; both are superseded.*
And the country page records that it serves 435 bytes to the guard and 14 050
bytes of HTML to a browser identity — **that has not been re-verified here,
and checking it would mean presenting a second identity after a first
verdict**, which the policy forbids. *The fact stands consigned and unchecked,
which is the honest state.*

**Cache, 2026-12-10:** both sitemaps came from the origin; 5 of 15 advertisement pages were 24.0 to 24.3 h old. No stale list established.
