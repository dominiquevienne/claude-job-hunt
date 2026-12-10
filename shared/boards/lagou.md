# Board measurement — 拉勾 Lagou (`www.lagou.com`, China): the technology-talent board — **the root and the rules path both answer a WAF JavaScript challenge** (a `{"_waf_…"}` token and an encrypted payload, ~96 KB, md5 moving); nothing read; consigned, never defeated (borne 2); no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: www.lagou.com, lagou.com -->
<!-- script: none -->
<!-- countries: CN -->
<!-- terms-read: forbids-automation · https://www.lagou.com/privacy.html · 2026-12-10 -->
<!-- content: indeterminate · **a real browser tab opened `https://www.lagou.com/` at 2026-12-08 14:20 UTC and ended on `/wn/` with `redirectCount` 0 — no same-origin HTTP redirect, so the hop was made by the first document's script; that `/` serves our client a WAF JavaScript challenge: taken as a challenge that resolved itself, bound 2 under the pilot's rule; the tab closed, nothing read** · 2026-12-08 -->
<!-- content: indeterminate · **`/` 200 ×2 (96 013 / 98 478 B, md5 3c6d6c6e4b1e / e0128a2eaa50), Tengine, no title: the body is a web-application-firewall challenge (`{"_waf_bd8ce2ce37":"…"}` followed by an encrypted blob). `/robots.txt` answers the same kind of body (98 936 B) — rules unread, `certain: False`; #156 had read them open on 2026-09-04** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:42Z: «用户不得使用任何机器人软件、脚本等其他方式，自动访问或登录本网站» and «不得采取任何爬虫、抓取、批量检索等手段对公开或非公开网站信息进行复制、收集». Both lines bind every user. No script is shipped, and no request goes to this host (#2273).

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement, not an adapter.*

```
GET https://www.lagou.com/             200 ×2 — a WAF challenge, not a page
GET https://www.lagou.com/robots.txt   200 — the same challenge
```

A 200 that carries a challenge is still a challenge.

## A tab is carried through the challenge by script (bound 2)

**Tab check for #1520, 2026-12-08 14:20 UTC.**

```
a real browser   https://www.lagou.com/   → https://www.lagou.com/wn/
                 the second document: navigate, 200, redirectCount 0,
                 title «互联网求职招聘找工作-上拉勾招聘…»,
                 body text 0 characters at 14:20:39Z — stopped there, the tab closed
```

- **Bound 2.** The hop from `/` to `/wn/` was made by the first document's
  script, not by an HTTP redirect. That first document is, to our client, the
  WAF challenge measured on 2026-12-07. The pilot's rule stops a tab check at a
  challenge **even one that resolves by itself in a few seconds**. Nothing was
  clicked, reloaded or bypassed, and no page was read: the `/wn/` text was not
  extracted.
- **Inferred, not observed**: the tab did not show the first document — the
  check began after it. (`history.length` read 2, which a fresh tab's empty
  page plus one navigation also gives — it proves nothing and is not used;
  correction of 2026-12-08 14:25 UTC.) That it was the challenge rests on the same `/`
  serving one to our client the day before, and on the script hop. A reload to
  see it would re-run the challenge and was not made.
- **Rules still unread**: `/robots.txt` serves the challenge to our client
  (2026-12-07), and the tab never asked for it — an absence of rules,
  `certain: False` (#283).
- **Not established**: what `/wn/` lists, how many vacancies, whether a sitemap
  is declared.
- **What would reopen it**: the root or the rules served without a challenge
  to our client — a later measurement, never a solver.
