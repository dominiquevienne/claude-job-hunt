# Board measurement — 58同城 58.com (`www.58.com`, China): the national classifieds platform, whose jobs section is one of China's largest blue-collar markets — the root redirects to the Beijing city site (`bj.58.com`), served; rules open (388 B); the jobs category is unmeasured; no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: www.58.com, bj.58.com, 58.com -->
<!-- script: none -->
<!-- countries: CN -->
<!-- terms-read: unreadable · https://bj.58.com/ · 2026-12-10 -->
<!-- content: indeterminate · **the one job list the site links, `bj.58.com/job/`, serves a captcha (2026-12-08): to our client «请输入验证码» (200, 7 230 B), and a real browser tab is redirected to `callback.58.com/antibot/verifycode` («访问过于频繁…验证码校验», «complete within five minutes»): bound 2, nothing read** · 2026-12-08 -->
<!-- content: measured · **`https://www.58.com/` redirects to `https://bj.58.com/`, 200 ×2 (119 648 B, md5 df6a6e877c66 identical), Tengine, «【58同城 58.com】北京分类信息 - 本地 免费 高效» — a per-city classifieds front. Rules 388 B, `*` open on `/` (both hosts). No count stated** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->

**The terms were not read**, 2026-12-10 at 18:54Z: The footer links a rules page (协议及规则公示专区) that answered an error, «入参错误». Read them before any script.

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement, not an adapter.*

```
_robots.allowed('bj.58.com', '/')   open, certain
GET https://www.58.com/             200 ×2 via bj.58.com
```

58.com is per city (`bj.` = Beijing): an adapter takes the city as its
parameter, and the jobs category under it is the next measure.

## The jobs category serves a captcha — to the tab too (bound 2)

**Measured 2026-12-08 for #1521: ab (00:29 UTC), cd (09:09–09:10 UTC) by
`bin/fetch-body.py`, the declared client; ab's tab at 14:29 UTC.**

```
our client   www.58.com/robots.txt   388 B — `Disallow: /*?*`: every query string refused in writing
             bj.58.com/robots.txt    77 B — refuses nothing
             bj.58.com/job/          200, 7 230 B — a captcha page «请输入验证码», no job link
             bj.58.com/              200, 119 648 B — links no other city host
             www.58.com/zp/          → 404.58.com (58.com's own 404 page)
a real tab   bj.58.com/job/          → callback.58.com/antibot/verifycode, 200,
                                     «请输入验证码» — stopped there, the tab closed
```

- **Bound 2, over HTTP and in the tab**: a captcha, never solved nor bypassed.
  The page prints the visitor's address; it is not copied here.
- **No other city list is known**: the pages read name none, and a city host
  is never composed.
- **Not established**: how many vacancies; no count stated.
- **What would reopen it**: a city list the site itself links, served without
  a challenge. Nothing is declared closed (the owner's call).

