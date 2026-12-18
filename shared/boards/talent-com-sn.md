# Board adapter — Talent.com Senegal (`sn.talent.com`, Senegal): the aggregator's Senegalese adverts — `talentcom.py --country sn`, **147 in the sitemap on 2026-12-10, 86 emitted, 54 older than 60 days set aside**

<!-- verified: 2026-12-18 -->

<!-- hosts: sn.talent.com -->
<!-- script: talentcom.py -->
<!-- countries: SN -->
<!-- terms-read: forbids-automation · https://sn.talent.com/terms-of-service · 2026-12-18 -->
<!-- content: measured · **`talentcom.py search --country sn`, 2026-12-10 07:20:14–07:25:12Z, exit 6: 1 of the 1 view-fr file read; 147 listed, 147 asked; 86 emitted, 1 gone (404/410), 6 without a readable JobPosting; 0 past their validThrough; 54 with no validThrough and posted more than 60 days ago.** `datePosted` of the 140 dated adverts read: 2025-10-06 to 2026-12-09; `addressCountry` SN on all 140 · 2026-12-10 -->
<!-- witness: the 147 addresses of the `view-fr` sitemap the host's rules declare; the host states no other total that was read · 2026-12-10 -->
<!-- terms: forbids-automation · 5. Utilisation interdite de nos Services · 2026-12-18 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 5. Utilisation interdite de nos Services:

> «dupliquer, reproduire, distribuer ou divulguer toute partie des Services sur tout support, y compris, sans s’y limiter, par tout « moissonnage » automatisé ou non automatisé à quelque fin que ce soit»

In English: to duplicate, reproduce, distribute or disclose any part of the Services on any medium, including, without limitation, by any automated or non-automated "harvesting" for any purpose.

<https://sn.talent.com/terms-of-service>, read 2026-12-18. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: read on the Senegalese edition of the terms, in French, last updated 2026-11-24.

Read on Senegal's own edition on 2026-12-18 07:14:26Z (`bin/fetch-body.py`, Claude-User, a single read under Q56 while the
host's pause was lifted): the clause is the French wording of the one first read on the Angolan edition on 2026-12-10. The
same list adds that no automated system, «robots» included, may send more requests than a human reasonably could in the
same time.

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
