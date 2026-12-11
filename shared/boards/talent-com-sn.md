# Board adapter — Talent.com Senegal (`sn.talent.com`, Senegal): the aggregator's Senegalese adverts — `talentcom.py --country sn`, **147 in the sitemap on 2026-12-10, 86 emitted, 54 older than 60 days set aside**

<!-- verified: 2026-12-10 -->

<!-- hosts: sn.talent.com -->
<!-- script: talentcom.py -->
<!-- countries: SN -->
<!-- terms-read: forbids-automation · https://ao.talent.com/terms-of-service · 2026-12-10 -->
<!-- content: measured · **`talentcom.py search --country sn`, 2026-12-10 07:20:14–07:25:12Z, exit 6: 1 of the 1 view-fr file read; 147 listed, 147 asked; 86 emitted, 1 gone (404/410), 6 without a readable JobPosting; 0 past their validThrough; 54 with no validThrough and posted more than 60 days ago.** `datePosted` of the 140 dated adverts read: 2025-10-06 to 2026-12-09; `addressCountry` SN on all 140 · 2026-12-10 -->
<!-- witness: the 147 addresses of the `view-fr` sitemap the host's rules declare; the host states no other total that was read · 2026-12-10 -->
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

**Off by default.** Until the user writes `boards.talent-com-sn.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `talentcom.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**One adapter, one host per country** (#2054): `--country fr` (the default, unchanged), `sn`, `ao`.

**The sitemap's `lastmod` is not freshness.** An advert posted on 2025-10-06 is in a sitemap dated
December 2026, and none of the 86 emitted writes a closing date. So an advert without `validThrough` is
emitted only when posted at most 60 days ago (`--max-age N` changes it). The 54 set aside may still be
open: that is not established.

**Exit 6** because 6 pages answered 200 with no readable JobPosting. They are counted, not guessed; the
French instance has the same case.

**It is an aggregator.** `aggregated_from` is the feed code the advert's own JobPosting carries in its
logo address (`workable-ats-org`, `recrutor-ats-organic`, `unesco`…). The same offer can be on Emploi
Dakar, GoAfrica or Africarrières; nothing is merged, because no shared identifier is established.

**The record:** title, employer, place, region, dates, contract, the O*NET code, the length of the
description. Its text is never copied. 2 s between requests; about five minutes a run.
