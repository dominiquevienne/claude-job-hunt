# Board adapter — BOSS直聘 BOSS Zhipin (`www.zhipin.com`, China): the largest Chinese recruitment platform by monthly users; its rules close `/job_detail/l*.html` and every query-string filter, and its path lists go through a security check — **`zhipin.py` reads the home page's showcase (108 adverts), a DECLARED SAMPLE, neither a list nor an order**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.zhipin.com, zhipin.com -->
<!-- script: zhipin.py -->
<!-- countries: CN -->
<!-- terms-read: forbids-automation · https://about.zhipin.com/agreement?id=registerprotocol · 2026-12-11 -->
<!-- content: measured · **2026-12-08 09:12:07Z: `zhipin.py jobs` read the home page's showcase — 108 `/job_detail/<id>.html` links (81 recommended cards, 27 under company blocks), 108 emitted, none in the refused `l*` fraction, each asked of the guard on its own path. A DECLARED SAMPLE, neither a list nor an order: the path lists answer 302 to the site's security check (`ab`, 00:18–00:31Z), never followed; every filter is a refused query string. The salary cell is empty in the served HTML; no recruiter identifier is carried.** · 2026-12-08 -->
<!-- witness: none — no count stated · 2026-12-07 -->
<!-- terms: forbids-automation · articles 4, 7.5 and 7.7 · 2026-12-11 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, articles 4, 7.5 and 7.7:

> «未经BOSS直聘公司的许可自行或授权、允许、协助任何第三人对平台内的任何信息内容进行非法获取；“非法获取”是指采用包括但不限于“蜘蛛”(spider)程序、爬虫程序、拟人程序等非真实用户或避开、破坏技术措施等非正常浏览的手段、方式，读取、复制、转存、获得数据和信息内容的行为»

In English: forbidden: unlawfully obtaining any content of the platform without its permission, that is, reading, copying, storing or obtaining data with spider programs, crawlers, programs that imitate a person and other users who are not real, or by ways other than normal browsing.

<https://about.zhipin.com/agreement?id=registerprotocol>, read 2026-12-11.

Article 4 says the same of tools made by others: «未经许可，不得通过其他第三方工具或运营平台获取BOSS直聘平台内的任何信息服务» (no information service of
the platform may be obtained through a third-party tool without permission). The whole agreement, version of August 2025,
was read in a tab: it sets no sum, article 8 asks for all losses to be made good, and no clause speaks of feeding an
artificial intelligence.

**Off by default.** Until the user writes `boards.zhipin.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j),
`zhipin.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the scan report names the board
as not read, with the clause. With the line it reads as before, in the user's name. The refusal stands either way. What follows was
measured before the sentence was found (#2273).

## What was measured

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement; the adapter followed on 2026-12-08 — see the last section.*

```
_robots.allowed('www.zhipin.com', '/')   open, certain
GET https://www.zhipin.com/              200 ×2
```

**A host-level «open» is a true answer about the wrong object** (#156): an
adapter must ask the guard per advert address, because `/job_detail/l*.html`
is closed and the rest of `/job_detail/` is not.

## The adapter, 2026-12-08 (#1518) — the showcase, declared as such

`ab` measured on 2026-12-08 00:18–00:31Z that the lists by path (`/c<city>-p<post>/`) answer 302 to
`/web/passport/zp/verify.html`, the site's security check, which is never followed (bound 2), and
that every filter is a query string the rules refuse. What the declared client is served is the
root (`bin/fetch-body.py`, 09:11:22Z, 200, 540 331 B): **108 advert links, none in the refused
`/job_detail/l*.html` fraction**; `_robots.allowed` opens `/job_detail/<id>.html` on its own path
and refuses an `l*` one, certain.

`zhipin.py jobs` reads that showcase, under the pilot's rule of 2026-12-08 (a declared sample of
public pages is built): two card shapes, 81 recommended cards (company in `span.name`) and 27 jobs
under company blocks (company in `h3`). **108 of 108, live at 09:12:07Z.** The scope is written above
`RUN_CONTRACT`, in every record's `listing_scope` and in the run's line: **chosen by the site, in no
established order, a sample and not a list.**

Carried: title, city, experience, education and tags as written, the company. The salary cell is
EMPTY in the served HTML (filled by script) and nothing is carried for it. The card's recruiter
identifiers (`data-bossid`, `data-securityid`) are never carried. Each advert is asked of the guard
on its own path (#156); an `l*` one would be refused and counted, not emitted.

