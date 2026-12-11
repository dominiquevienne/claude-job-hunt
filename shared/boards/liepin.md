# Board adapter — 猎聘 Liepin (`www.liepin.com`, China): the board for mid- and senior-level roles and headhunters — `liepin.py` walks the lists the site renders BY PATH, by their own pager

<!-- verified: 2026-12-08 -->

<!-- hosts: www.liepin.com, liepin.com -->
<!-- script: liepin.py -->
<!-- countries: CN -->
<!-- terms-read: forbids-automation · https://wow.liepin.com/t1008237/index.html?agreementType=A0001 · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `liepin.py jobs --path /city-bj/career/10101/` read 10 pages, 400 distinct adverts (248 by employers, 152 by headhunters), 0 repeated, 0 unreadable, between 08:16:29 and 08:17:01Z; page 10 links no further page. The list states no total. Query strings are refused by the rules (`Disallow: /*?*`) and never written; the API behind `/zhaopin/` needs the page's security tokens and is not taken (#1519).** Earlier: `/` 200 ×2 (372 071 B), rules 178 B, no sitemap · 2026-12-08 -->
<!-- witness: none — no count stated · 2026-12-07 -->
<!-- terms: forbids-automation · § 4.4 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 4.4:

> «非法抓取（采用程序或者非正常浏览等技术或其他手段获取内容数据的行为，包括但不限于采用“蜘蛛”程序、爬虫程序、拟人程序等非真实用户»

In English: forbidden: unlawful capture, that is, obtaining content data with programs, abnormal browsing or other technical means, «spider» programs, crawlers, programs that imitate a person and other users who are not real included.

<https://wow.liepin.com/t1008237/index.html?agreementType=A0001>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Spaces left by the page between characters are removed from the quotation. § 6.2 also forbids using data taken from the
platform to design algorithms or to generate, train or optimise AI models, which this plugin does not do.

**Off by default.** Until the user writes `boards.liepin.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `liepin.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement, not an adapter.*

```
_robots.allowed('www.liepin.com', '/')   open, certain
GET https://www.liepin.com/              200 ×2
```

#156 names the enumerator: the `/zhaopin/` path walk.

## The adapter, 2026-12-08 (#1519) — paths only, by the site's own pager

ab measured on 2026-12-08 00:15–00:25Z that `/zhaopin/` fills its list in the
browser from `POST api-c.liepin.com/…pc-search-job`, which answered
`{"code":"-1400"}` to two requests built from the page's chunk: the site's
request wrapper draws on a security script, and rebuilding that is working
around an anti-bot. **That route is not taken.**

The site's SEO pages are another matter: server-rendered, and paged by PATH.
Measured by cd, one read per path, `bin/fetch-body.py`, declared client:

    /robots.txt                          08:13:55Z  200      178 B   `Disallow: /*?*`, /user/, /hunter/* …
    /                                    08:13:57Z  200  374 105 B   64 advert links, 13 city pages
    /city-bj/                            08:14:11Z  200  385 400 B   1 125 trade pages linked
    /city-bj/career/10101/               08:14:27Z  200  225 275 B   40 cards, pager /pn0/ … /pn4/ and «下一页»
    /city-bj/career/10101/pn1/           08:15:15Z  200  224 617 B   40 cards, none of page 1's
    /job/1987150787.shtml                08:14:14Z  200  187 359 B   a schema.org JobPosting

```
liepin.py careers --city bj                       the trade pages a city page links
liepin.py jobs --path /city-bj/career/10101/      one list, by its own «下一页», 10 pages at most by default
```

**What a card carries**: `kind` (`employer` for `/job/<id>`, `headhunter` for
`/a/<id>`; the two id spaces are kept apart in `ledger_id`), title, place,
**the salary as written** (`20-40k`, `40-70k·14薪`, `面议`), the labels
(experience, education, perks), the employer and its tags. **No number and no
currency are derived from the salary**: the page writes `k` and never names
the currency. **The recruiter on each card — a person's name and job title —
is never carried.**

**Scope.** One run reads ONE list. This board is national and very large;
nothing here enumerates it, and nothing claims to. On 2026-12-08 the first
list walked ended at page 10 (400 adverts) with no further link: whether the
host stops every list at 400 or that list held exactly 400 is NOT known, since
no page states a total.

