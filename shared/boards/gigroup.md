# Board adapter — Gi Group (`www.gigroup.it`, Italy): the agency's offers list — shipped as `gigroup.py`, **4 299 of the 4 299 the list states on 2026-12-08, 162 of them training courses**

<!-- verified: 2026-10-06 -->

<!-- hosts: www.gigroup.it, gigroup.it -->
<!-- script: gigroup.py -->
<!-- countries: IT -->
<!-- terms-read: none-found · https://www.gigroup.it/ · 2026-12-12 -->
<!-- content: measured · **`gigroup.py jobs` read 4 299 of the 4 299 «Guarda le nostre 4299 offerte di lavoro», 215 pages of 20, 0 unreadable, 2026-12-08 01:14:12–01:21:27Z; 162 are training courses (`/corsi-dettaglio/`), flagged `course`.** Earlier: read 2026-10-06 — the root answers 200 with 497 590 B and 23 177 characters of text OUTSIDE any script, so it is server-rendered; it carries 669 `href` of which 397 sit under `/offerte-lavoro`, one `application/ld+json` block and an `@graph` key, meaning any check posed at the JSON top level would read NOTHING · 2026-10-06 -->
<!-- witness: «Guarda le nostre 4299 offerte di lavoro» on 2026-12-08, reached 4 299 of 4 299 · 2026-12-08 -->
<!-- witness-2026-10-06: none measured — no board-stated total was read, and 397 is a count of links ON THE ROOT and not a count of the board · 2026-10-06 -->

## Measured 2026-10-06 — 397 advert links on the root, and the structure is nested


Opened under **#949**, tranche 3 — the Italian staffing agencies, the ATS and the
sector board. *The owner opened the campaign by tranches on 2026-10-06, verbatim
« oui, ouvre #949 par tranches, commence par l'Italie ».*

**The guard was taken on EVERY host form separately, in a turn DISTINCT from the
retrieval, because `robots.txt` binds a HOST and not a brand.** Eleven forms were
guarded across this tranche; nine answered `state: read` and two `unrecognised`,
all open, **and not one carries a `Crawl-delay`** — so the pace is ours, and an
absent delay is not an absence of rate limiting. *Retrieval through
`bin/fetch-body.py` under the declared identity, provenance written beside each
body.* No contact value is reproduced anywhere below; counts only.

```
www.gigroup.it/      200   497 590 B   md5 97a854cb674d
texte hors <script>/<style>        23 177 caracteres      -> servi, pas une coquille
href                               669
  /offerte-lavoro                  397      <- le chemin d'annonce
  /lavoro 9 · /orientamento 8 · /offerte-formazione 4 · /formazione 2
application/ld+json   1       @graph   1
```

**THE `@graph` KEY IS THE TRAP AND IT IS WHY IT IS RECORDED HERE.** *On
`somon-tj.md`, measured the day before, the single `ld+json` block had exactly two
top-level keys — `@context` and `@graph` — so reading `@type` at the top level
returned nothing and a check posed there would publish «this page carries no
`JobPosting`».* **The shared reader `_ldjson.postings()` finds it in all three
forms; the hazard is in a hand-written check.** *This card does NOT claim a
`JobPosting` is present: the block was not parsed, only its keys counted.*

## What is NOT established

- **No advert page was fetched**, so the per-advert shape is unread.
- **397 is a link count on ONE page, not the size of the board.** No total was read
  from the site, and `/offerte-lavoro` may paginate or may be a facet.
- **Whether `/offerte-lavoro` enumerates or filters is unknown** — a path prefix
  reads like a NATURE and is not one.

## Shipped 2026-12-08 — `gigroup.py` (#1079)

**The list states its total and is walked to it.** `/offerte-lavoro/` (WordPress, server-rendered) says «Guarda le nostre **4299** offerte di lavoro»; its pager writes `?npage=2` … `?npage=215`, twenty a page. **Run 2026-12-08 01:14:12–01:21:27Z: 215 pages, 4 299 distinct of 4 299, 0 unreadable.** The 397 links of 2026-10-06 were the root's, not the board's.

**Three traps, each measured on the live list:**
- **The `data-job` JSON sits inside single quotes with the title's apostrophe left raw** («TUTOR PER ATTIVITA' DIDATTICHE»): read up to its closing `}'>`, never to the first quote.
- **An offer number can be a letter and digits** (`A1818`, a second source `ggp-job-source-a`): a digits-only key lost one card of page 1.
- **Training courses are listed among the offers and counted in the total**: `/corsi-dettaglio/formazione-<città>-<title>/<id>/`, **162 of 4 299**, grouped around pages 60–72. A first sweep that knew only `/offerte-lavoro-dettaglio/` read 4 137 and declared 162 unreadable (exit 6). They are now read and flagged `course: true`.

**Each record**: title, offer number (the key), codified role, sector, professional area, province, «Luogo di lavoro», «Modalità», the tags (area, contract, shifts), «Annuncio pubblicato N giorni fa», `featured` («In evidenza», 4 on page 1). No free text is carried, so no contact can be.

The rules: `*` refuses facets (`/*?*vt=`, `/*?*radius=`, `*offerta=*` …), none of `?npage=`; the file's `Crawl-delay: 120` belongs to `Bingbot` alone. 2 s are ours.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. The privacy page it links was read too. Nothing was found to quote; this is not a permission.
