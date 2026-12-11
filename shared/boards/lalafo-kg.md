# Board adapter — Lalafo, jobs (`lalafo.kg`, Kyrgyzstan): the classifieds' «Вакансии» subcategory only, never «Резюме» — **6594 distinct vacancies against the 6607 its `ads_count` states**, within a declared 1 %; the advertiser's phone never emitted; adapter `lalafo_kg.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: lalafo.kg -->
<!-- script: lalafo_kg.py -->
<!-- countries: KG -->
<!-- terms-read: personal-use · https://lalafo.kg/page/user-agreement · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1556): «Работа» (category 2074, «14 669 вакансий» at 12:58 UTC) mixes vacancies and résumés; its own link section splits «Вакансии» (`/kyrgyzstan/vakansii`, 2109) from «Резюме» (2075). `lalafo_kg.py list` reads 2109 only and keeps a card only when its `ad_label` is «Вакансия». The pages are server-rendered (`__NEXT_DATA__` react-query `listingFeed`), 24 cards each — 20 plus promoted ones that recur page to page — newest update first. The full walk of 12:48–12:55 UTC (391 pages, 9357 cards): 6594 distinct vacancy ids against the subcategory's `ads_count` 6607 (13 apart, 0.2 %) and the feed's `totalCount` 7806 — `ads_count` is the witness, compared within a declared 1 %; `totalCount` is not a count of distinct vacancies. Every card carries the advertiser's `mobile`: never emitted. The description's numbers are scrubbed; the guard that kept date-shaped numbers let two phones through on the first walk and was replaced. Rules open (only `*/ajax/*`, payment, analytics APIs refused); Cloudflare serves its background `jsd` script, not a challenge** · 2026-12-07 -->
<!-- witness: the subcategory's own `ads_count`, printed beside the distinct ids — «6 594 emitted, the board states 6 607 (`ads_count`) — 13 apart, within the declared 1 %» on the walk of 2026-12-07 12:55 UTC · 2026-12-07 -->
**Shipped 2026-12-07 for #1556.** Measured 12:55–13:10 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://lalafo.kg/robots.txt                     200, 256 B — * : */ajax/*, payment, two analytics APIs, chunks, svgs, fonts
GET https://lalafo.kg/kyrgyzstan/rabota              200 — ads_count 14 669 (vacancies AND résumés), links to «Вакансии» and «Резюме»
GET https://lalafo.kg/kyrgyzstan/vakansii            200 — 24 cards, _meta totalCount 7 807, pageCount 391, ads_count 6 607
GET https://lalafo.kg/kyrgyzstan/vakansii?page=2     200 — 24 cards, one promoted card shared with page 1
lalafo_kg.py list (12:48–12:55 UTC)   9 357 card(s) over 391 page(s); 6 594 distinct vacancy id(s)
```

*What it never gives:* résumés, the advertiser's phone and name. *A daily
run can stop early:* `--since-days N` ends at the first page whose
non-promoted cards were all updated more than N days ago.

## Before the adapter — the country search that found it

**Found by the Kyrgyzstan search of #1375 (a country never searched) — the
hosts the country page already named, measured 2026-12-07 08:03–08:13 UTC by
the declared client, the guard on the exact path first, `bin/fetch-body.py`,
two reads.** The method is written on #1375; no composed host names. *A
measurement, not an adapter.*

```
_robots.allowed('lalafo.kg', '/kyrgyzstan/rabota')   open, certain
GET https://lalafo.kg/kyrgyzstan/rabota              200 ×2 — «14932 вакансий»
```

## What the terms of use say

Read on 2026-12-11, at the address in this card's header, in a tab: the words for robots, copying, penalties and artificial intelligence were searched, then their paragraphs read.

§ 2.22.2, the user undertakes:

> «не копировать, не воспроизводить, не изменять, не распространять и не представлять общественности любую информацию, содержащуюся на Сервисе без предварительного письменного разрешения Администрации»

In English: not to copy, reproduce, change, distribute or present to the public any information of the service without
prior written permission. § 2.22.1 forbids putting a heavy load on it. Robots are named only in § 4.5 and § 4.6, where the
site declines responsibility for them. **The reading applied:** it restricts what is kept and published, not the reading.
