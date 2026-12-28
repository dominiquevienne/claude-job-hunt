# Board adapter — Talent.com Canada (`ca.talent.com`, Canada, #2904): the aggregator's Canadian adverts — `talentcom.py --country ca`, **off by default: the publisher refuses automated access in writing**

<!-- verified: 2026-12-28 -->

<!-- hosts: ca.talent.com -->
<!-- script: talentcom.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://ca.talent.com/terms-of-service · 2026-12-28 -->
<!-- content: measured · one reading under Q56 while the host's pause was lifted (owner, 2026-12-27, Q105), `bin/fetch-body.py` as Claude-User: `robots.txt` (2026-12-28 01:30:46Z, 2 157 B, md5 399f0b2ac007): `*` only, refusing `/redirect*`, `/api/`, `/search-jobs/*`, `/ajax/*`, `/*/convert*` and others; `/view?id=…` permitted with `certain: True`, no `Crawl-delay`; six sitemaps declared, among them `view-en`. `view-en/sitemap.xml` (01:31:53Z, 10 224 B, md5 35cff03af2dc): 79 children. `view-en-1` (01:31:56Z, 1 150 109 B, md5 bfa9a52668ad): 10 000 `/view?id=` addresses. One advert (01:31:58Z, 364 815 B, md5 283b3000be5f): a JobPosting read by the existing parser, `addressCountry` CA, `datePosted` equal to its sitemap `lastmod`. No run yet · 2026-12-28 -->
<!-- witness: none yet — the 79 `view-en` files the host's rules declare, of up to 10 000 addresses each; the host states no other total that was read · 2026-12-28 -->
<!-- terms: forbids-automation · 5. Prohibited use of our Services · 2026-12-28 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 5. Prohibited use of our Services:

> «duplicating, reproducing, distributing, or disclosing any part of the Services in any medium, including without limitation by any automated or non-automated "scraping" for any purpose»

<https://ca.talent.com/terms-of-service>, read 2026-12-28 01:31:27Z (HTTP 200, 674 100 B, md5 631393605957). No
directive of `robots.txt` repeats it, so `allowed()` cannot see it. The same list adds that no automated system,
«robots» and «spiders» included, may send more requests than a human could with a browser in the same time.

Scope: read on the Canadian edition of the terms, in English, last updated 2026-11-24 — the same clause as the
Angolan (Portuguese) and Senegalese (French) editions.

**Off by default.** Until the user writes `boards.talent-com-ca.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `talentcom.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads in the user's name. The refusal
stands either way.

**Where the terms address came from:** a web search did not give it; the home page (01:31:12Z, read once) links
`/terms-of-service` in its footer. No address was composed.

## What the script reads

The same route as France (#1105): `view-en/sitemap.xml`, its children, then each `/view?id=<digits>` advert's own
JobPosting. **Canada is large** (79 files of up to 10 000), so there is no age limit by default and `--since` is the
route; `--files N` bounds a run. The country of a record is the advert's own `addressCountry`, never the host's.

**It is an aggregator.** `aggregated_from` is the feed code the advert's JobPosting carries in its logo address.
The same offer can be on Randstad Canada or Job Bank; nothing is merged.

**The record:** title, employer, place, region, dates, contract, the O*NET code, the length of the description.
Its text is never copied. 2 s between requests.

**Not yet established:** no run has been made, so no emitted count, share of English and French adverts, or
spread of dates is known.
