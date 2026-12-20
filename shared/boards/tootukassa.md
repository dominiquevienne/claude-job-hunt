# Board adapter — Töötukassa (`www.tootukassa.ee`, Estonia): the public employment service — shipped as `tootukassa.py`, **the job-offer sitemap its rules name, 1 394 offers**; the list and its API are refused in writing, so no employer and no place

<!-- verified: 2026-12-08 -->

<!-- hosts: www.tootukassa.ee -->
<!-- script: tootukassa.py -->
<!-- countries: EE -->
<!-- terms-read: none-found · https://www.tootukassa.ee/et · 2026-12-11 -->
<!-- content: measured · **`tootukassa.py list` read the index and its 3 pages on 2026-12-08 16:27:20–16:27:50 UTC: 1 394 distinct offers** (4 182 addresses: each offer in Estonian, English and Russian), title from the address's slug, `lastmod` on all · 2026-12-08 -->
<!-- witness: none — the sitemap states no total, and the page that states one is fed by `/web/graphql`, refused in writing · 2026-12-08 -->

**The first of Estonia's order of market (the pilot's queue of 2026-12-08: the
countries with a single adapter — CV.ee — public service first), measured 2026-12-08
16:23–16:27 UTC; issue #1791.**

```
rules        /robots.txt                          200, 2 048 B — Crawl-delay 10; Disallow /web/, /etootukassa/,
                                                  /et/toopakkumised? …; Allow /web*/sitemap.xml;
                                                  Sitemap /web/joboffers/sitemap.xml
the list     /et/toopakkumised                    200, 140 797 B — an Angular shell, no offer in the markup
an offer     /et/toopakkumised/massoor-846351     200, the same shell, no JSON-LD
the data     /web/graphql                         REFUSED (Disallow /web/) — every route, a tab included
the sitemap  /web/joboffers/sitemap.xml           an index of ?page=1..3 → 4 182 <url>, 1 394 offers
```

A tab opened before the API's address was known showed «2131 tööpakkumist»
(16:26 UTC); it was closed and nothing was read through it again. The figure is
not compared with the 1 394: it came from the refused API.

## What the record is

The id, the Estonian address, the title — **the slug's words as the site wrote
them, ASCII without diacritics** («turvatootaja» for «turvatöötaja») — and the
sitemap's `lastmod` (not a publication date). No employer, no place, no offer page.

CV.ee (`cv-ee.md`) showed 2 427 offers «mediated by Töötukassa» in September: the
public service's offers also reach the user through `cvonline.py`, with their fields.

**The State's own vacancies are here too** (2026-12-20). The Ministry of Finance's guide for public-sector institutions, «Juhend tööpakkumiste sisestamiseks ametiasutustele» (2023-11), tells them to post their vacancies in e-Töötukassa and to flag the civil-servant posts. It was read by `bin/fetch-body.py` at 13:44:07Z from `https://www.fin.ee/sites/default/files/documents/2023-11/Juhend%20t%C3%B6%C3%B6pakkumiste%20sisestamiseks%20ametiasutustele.pdf`. So Estonia's State recruitment portal is this board, already read by `tootukassa.py`, and no separate card was opened (pilot's step 2, 2026-12-20).
