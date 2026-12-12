# Board adapter — hh.md (`hh.md`, Moldova): a Moldovan board in Russian and Romanian run by HeadHuner SRL — shipped as `hhmd.py`, **its catalogue `/работа` walked page by page, 11 372 of the 11 372 it states on 2026-12-08, every one in its vacancy sitemap**; not the HeadHunter network (owner's decision, 2026-12-08)

<!-- verified: 2026-12-08 -->

<!-- hosts: hh.md, www.hh.md -->
<!-- script: hhmd.py -->
<!-- countries: MD -->
<!-- terms-read: none-found · https://hh.md/ · 2026-12-12 -->
<!-- content: measured · **`hhmd.py list`, 2026-12-08 11:32:40–11:51:41 UTC: `/работа`, 569 pages of 20, 11 372 distinct vacancies against the catalogue's stated 11 372 (`#foundReg`), all 11 372 among the `<loc>` of the declared `sitemap-vacancies.xml` (11 379 entries; the 7 others are the VIP ads, shown in a side strip, not in the catalogue)** · 2026-12-08 -->
<!-- content: measured · (2026-12-07, before the adapter) **`https://hh.md/` 200 ×2 (159 605 B, md5 cfad9efb7fa2 / fb08fca967e5), nginx/1.22.1, «Работа в Молдове, Работа в Кишиневе. Вакансии. Кишинев, Тирасполь, Бельцы»; the page states «всего 47423 вакансии». Rules 287 B, `*` open, `Sitemap: https://hh.md/sitemap.xml`. The only `hh.*` host in the markup is `hh.md` itself** · 2026-12-07 -->
<!-- witness: the catalogue states 11 372 (`#foundReg`) + 7 VIP (`#foundVip`); 11 372 read, equal; the header's «всего 47 502 вакансии» is a running total of adverts ever posted, not compared · 2026-12-08 -->
<!-- witness: the page states «всего 47423 вакансии» · 2026-12-07 -->

## The adapter, 2026-12-08 (#1499)

**Decision of the owner, 2026-12-08 (Q8: «non»)**: the 14.09 exclusion of the
HeadHunter network does not reach this host without proof of membership. Nothing
here proves it: the markup names no `hh.ru` host, and the contact page is
«HeadHuner SRL» (`/контакты-HeadHuner-SRL`).

```
rules       287 B   * open; /cp/ /user_panel/ /post/ /REST/ /funct/ /ajax.php … refused
catalogue   /работа «Все вакансии Молдовы», 20 cards a page, pager /работа?p=N (569)
            #foundReg 11 372 · #foundVip 7   (the page's own script)
sitemap     sitemap-vacancies.xml: 11 379 <loc>  (sitemap-resumes.xml is CVs: never read)
header      «всего 47 502 вакансии» — 47 423 the day before: a running total, not a count
```

**Run of 2026-12-08 11:32:40–11:51:41 UTC**: 569 pages, 11 372 distinct, equal to
`#foundReg`; all 11 372 in the vacancy sitemap, whose 7 other entries are the VIP
ads (a side strip, not walked). Each card gives title, employer, city, pay when
shown, field and a date label («Сегодня», «Вчера» or a date — only a date becomes
`posted`). **No advert page is opened**: it carries the contact. Some slugs carry
a replacement character (`��`) in the site's own links; the id at the end of the
address is the key.
**Found by the Moldova search of #1380 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 07:03–07:05 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1380; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('hh.md', '/')   open, certain
GET https://hh.md/              200 ×2 — «всего 47423 вакансии»
```

*Observed without concluding:* the name echoes HeadHunter, whose network the
owner excluded on 14.09 by its hosts (the network's card `shared/boards/hh.md` lists `api.hh.ru`,
`hh.ru`, `hh.kz`, `hh.uz`, `rabota.by`, `zarplata.ru`). Whether this host
belongs to it is a question for the owner, not a conclusion here.

## What the terms of use say

Read on 2026-12-12: the links of the page were searched for terms, conditions and legal notices.

The site links no terms of use from its home page. Nothing was found to quote; this is not a permission.
