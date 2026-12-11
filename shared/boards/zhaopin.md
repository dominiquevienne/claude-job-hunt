# Board adapter — 智联招聘 Zhaopin (`www.zhaopin.com`, China): one position page at a time — the first 20 national offers of each of the 900 positions the front page links; the rules refuse every query string and the `/sou/` walks redirect into one; no count is stated, so the witness is internal; adapter `zhaopin.py`

<!-- verified: 2026-12-07 -->

<!-- hosts: www.zhaopin.com, zhaopin.com -->
<!-- script: zhaopin.py -->
<!-- countries: CN -->
<!-- terms-read: forbids-automation · https://rd6.zhaopin.com/aboutus/legal/service · 2026-12-11 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1517): the rules (592 B) refuse to `*` every query string (`/*?*`), `*/api/*`, `/*.json*`, `/*.js*`. `/sou/jl530/` and `/sou/jl530/p2` — the path walks #156 named — redirect to `/jobs/?jl=530`, refused; the adapter re-takes the guard on every redirect target (exit 7). `/position/<slug>/` stays a path: 200, server-rendered, `__INITIAL_STATE__.positionList` = 20 offers, national (`jl` 489), in the page's own order (`order` 11 — not date order). «Load more» calls the refused `/api/`. No count: `positionCount` is 0 and `hasMore` False even for 会计 nationally. `zhaopin.py search --position java --position kuaiji --position xiaoshou` (12:51 UTC): 60 cards, 60 distinct offers; `positions` lists the 900 slugs the front page links with their names. Each record: job number, title, company, city, district, salary as written, experience, education, publication time; `displayPhoneNumber` and the recruiter card never emitted** · 2026-12-07 -->
<!-- witness: none stated — the adapter prints, per position, the cards served against the records emitted, and says on every run that the board's size is not known from here · 2026-12-07 -->
<!-- terms: forbids-automation · «特别提示» · 2026-12-11 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «特别提示»:

> «“非法获取”是指采用包括但不限于“蜘蛛”(spider)程序、爬虫程序、拟人程序、自动化脚本、数据挖掘工具等非真实用户操作的手段»

In English: «unlawfully obtaining» means using spider programs, crawlers, programs that imitate a person, automated scripts, data mining tools and other means not operated by a real user.

<https://rd6.zhaopin.com/aboutus/legal/service>, read 2026-12-11.

The same paragraph forbids, without prior written permission, using any content of the platform for artificial
intelligence: «尤其禁止将平台任何信息内容用于包括但不限于人工智能（AI）、机器学习（ML）、深度学习等算法模型的训练、开发、测试、优化、迭代、微调及模型部署等相关行为»
(training, development, testing, optimisation, iteration, fine-tuning and deployment of models). The agreement, in force
since 2026-07-15, says it binds visitors without an account too. It was searched in a tab, not read line by line.

Held: its terms also forbid using any of its content with an artificial intelligence, deployment of a model included, and the owner has not settled that clause.

**Off by default, and held.** The clause on artificial intelligence waits for the owner's decision, so even the line
`boards.zhaopin.terms_acknowledged: true` in the user's `config.yml` does not open this board for now (`shared/setup.md` 5j):
`zhaopin.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the scan report names the board
as not read, with the clause. What follows was
measured before the sentence was found (#2273).

## What was measured

**Shipped 2026-12-07 for #1517.** Measured 12:44–12:52 UTC by the declared
client:

```
GET https://www.zhaopin.com/robots.txt          200, 592 B — * : Disallow /*?* */api/* /*.json* /*.js* …
GET https://www.zhaopin.com/sou/jl530/          → /jobs/?jl=530 (refused by /*?*; followed once by fetch-body.py before this was seen)
GET https://www.zhaopin.com/position/dianligongchengshi/   200 — 20 offers, jl 489, positionCount 0, hasMore False
GET https://www.zhaopin.com/position/kuaiji/    200 — 20 offers (会计), hasMore False — not a completeness signal
zhaopin.py search --position java --position kuaiji --position xiaoshou   60 card(s), 60 distinct offer(s)
zhaopin.py positions                           900 position slug(s) linked from the front page
```

*What it never gives:* the board's size, the offers past the first 20 of a
position (the «load more» is the refused `/api/`), the recruiter's phone and
card. *A search term the front page does not link has no path form.*

## Before the adapter — the country search that found it

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement, not an adapter.*

```
_robots.allowed('www.zhaopin.com', '/')   open, certain
GET https://www.zhaopin.com/              200 ×2
```

#156 names the enumerator: path walks (`/sou/<place>/<keyword>/`), no sitemap.
