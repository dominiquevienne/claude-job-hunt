# Board adapter — Jobs.se (`jobs.se`, Sweden): shipped as `jobs_se.py` — the whole list `/lediga-jobb`, each advert from its card; `--details N` reads the source, the deadline and `same_as` on N adverts

<!-- verified: 2026-12-10 -->

<!-- hosts: jobs.se -->
<!-- script: jobs_se.py -->
<!-- countries: SE -->
<!-- terms-read: no-clause · https://jobs.se/villkor · 2026-12-10 -->
<!-- content: measured · **`jobs_se.py list --limit 40 --details 40`, 2026-12-10 07:58:21–07:59:44Z, exit 0: 2 list pages of 825, 40 adverts opened, 0 unread: same_as Platsbanken 13, Varbi 1; LinkedIn 19, other 7; JSON-LD place «Vara» on 11; no deadline on 39.** · 2026-12-10 -->
<!-- content: measured · **`jobs_se.py list`, 2026-12-10 12:58:04–13:25:39Z, exit 0: 825 pages of 825, 0 unread; 16497 read of 16497 stated; 3089 emitted, 13406 older than 60 days, 2 scholarships, 0 tenders, 0 misread** · 2026-12-10 -->
<!-- witness: the list states its total, «16497 annonser» (2026-12-10 07:53Z) · 2026-12-10 -->

**What it is:** an aggregator. Its advert pages say so («Den här annonsen kommer från en extern källa») and
their apply button leads to the source: Platsbanken, LinkedIn, Varbi, an employer's own site.

**Rules:** Claude-User falls under `*`, which allows the list, `?page=N`, the adverts and the sitemaps, and
refuses `/api/`, `/profile`, `/*?q=`, `/*?ort=`, `/*?lan=`. The adapter asks for nothing but
`/lediga-jobb`, its pager and `/jobb/<slug>`. Tenders live under `/upphandlingar`, never asked; a card
linking one would be counted apart, never emitted.

**Terms of use:** <https://jobs.se/villkor>, read 2026-12-10 13:28:04Z, one paragraph on advertisers, refunds and VAT. Nothing
on automated access or copying.

**The route:** `/lediga-jobb` shows 20 cards a page and names its last page. The walk reads to that
page, about 27 minutes. The 16 497 cards came out newest first with no exception on 2026-12-10, but the site does not
promise that order, so an old card never stops the walk; `--pages N` is the user's own stop, and the run says so.

**From the card:** title, employer, place, employment, category, day of publication, URL. **The card has no
deadline and no source.** The id is the 13 hex digits that end the address: the slug before them is written
in two spellings (`…administrator-75-…` on the card, `…administrat-r-75-…` on the advert). `place` is as
shown, and often only «Sverige».

**The window:** adverts published more than 60 days ago are counted and not emitted (`--max-age`, `0` lifts it).
**Most of the list is older than that:** on 2026-12-10, 3 089 of 16 497 were inside the window; 9 476 were published from
2025-12 to 2026-03.

**Empty or thin fields, over the 16 497:** employment is missing on 1 916 cards (12 %); the place is only «Sverige» on
4 710 (29 %); 21 say «Distans» (remote) and get no country. All other fields are filled. 39 cards say «Vara» themselves, with
its county: those may well be the town.

**`--details N`** opens the first N adverts of the window, and adds:
- `aggregated_from`, the host of the apply button. The link itself is never opened.
- `same_as`, only from an id written in that link: `platsbanken:<id>`, `varbi:<tenant host>:<jobID>`. Never
  from a title. **Without `--details` no record carries `same_as`: unread, not denied.**
- `closes`, the advert's deadline. Recent adverts rarely have one (1 of 40). Old ones mostly carry the same
  day: **2027-01-17 on 7 of 8 adverts of 2025 and 2026-02**, of different employers. It looks like a filler; it is
  kept as written and the run prints the commonest day.
- `advert_place`, the place of the JSON-LD. **«Vara» is suspect**: on the 40, all 11 «Vara» sit on adverts whose
  card says only «Sverige». Counted, never corrected, never used to decide. `place` stays the card's.

**Not carried:** the description, where recruiters' names and telephones are. A telephone or e-mail in a
title is withheld and declared, and removed from the address, which repeats the title (3 titles of 16 497 held a
telephone; the site answers on the id that ends the address). A name can still slip through in a title, or as the
employer when the employer is a person.

**Sitemap:** the 25 declared `sitemap-content-N.xml` hold 17 180 advert addresses (2026-12-10 07:54Z), address and `lastmod` only:
no title, employer or place. Against the walk of the same morning, 687 of them were not on the list and 4 listed adverts were
not in them. Six of the 687 were opened: all six still showed an apply button and no deadline, published from 2025-12-09 to
2026-10-23. So the list does not show everything the site holds; why is not established, and the adapter does not read them.
