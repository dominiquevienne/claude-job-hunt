# Board measurement — 前程无忧 51job (`www.51job.com`, China): the other incumbent board, with the deepest CV database — served (173 KB) with ~360 job links; **its `/robots.txt` answers an HTML page (29 KB), so there are no rules to read**; no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: www.51job.com, 51job.com -->
<!-- script: none -->
<!-- countries: CN -->
<!-- terms-read: forbids-automation · https://we.51job.com/service · 2026-12-10 -->
<!-- content: indeterminate · **every listing route goes through an Aliyun WAF challenge (2026-12-08): `jobs.51job.com` (rules path and a category page linked from the root) and `msearch.51job.com` (behind `m.51job.com` company lists) serve the challenge to our client; a real browser tab on `jobs.51job.com/xinmeitiyunying/` was carried through it — its document was loaded with the WAF's `?timestamp__1258=` token, the challenge solved by itself in the tab: bound 2, nothing read** · 2026-12-08 -->
<!-- content: measured · **`/` 200 ×2 (173 360 / 173 319 B, md5 771a1b7ec010 / 5b2442caba50), nginx, «招聘网_人才网_找工作_求职_上前程无忧»; 364 `href` naming a job path. `/robots.txt` 200 with 29 593 B of HTML — `_robots.allowed` → open, `certain: False` (state `unrecognised`); #156 had read rules on 2026-09-04. No count stated** · 2026-12-07 -->
<!-- witness: none — no count stated · 2026-12-07 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:51Z: «未经51Job事先书面同意，不允许全部或部分复制、转载、使用、修改、链接、汇编、发表、抓取或以其他任何方式使用». No script is shipped, and no request goes to this host (#2273).

**Found by the China search of #1368 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
07:16–07:18 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1368; no composed
host names. Issue #156 had guarded the same six hosts on 2026-09-04. *A
measurement, not an adapter.*

```
_robots.allowed('www.51job.com', '/')   open, certain False (the rules path serves HTML)
GET https://www.51job.com/              200 ×2
```

## Every listing route is behind an Aliyun WAF challenge — the tab too (bound 2)

**Measured 2026-12-08 for #1522: ab (00:27 UTC), cd (08:22–08:23 UTC) by
`bin/fetch-body.py`, the declared client; ab's tab at 14:29 UTC.**

```
our client   www.51job.com/                        200, 174 234 B — no advertisement on it
             jobs.51job.com/robots.txt             200, 95 869 B — the WAF challenge (`aliyun_waf_aa`)
             jobs.51job.com/xinmeitiyunying/       200, 95 825 B — the WAF challenge, no job link
             we.51job.com/pc/search                an application shell; its rules path serves HTML
             m.51job.com/jobs/all/co4796242.html   → msearch.51job.com, the WAF challenge (98 980 B)
a real tab   jobs.51job.com/xinmeitiyunying/       its document loaded as
                                                   `…/xinmeitiyunying/?timestamp__1258=<token>`,
                                                   navigate, 200 — stopped there, the tab closed
```

- **Bound 2, over HTTP and in the tab.** The `timestamp__1258` token is the
  WAF's own proof: the challenge ran in the tab and resolved by itself before
  the page came. The pilot's rule stops a tab check at a challenge even then.
  Nothing was solved by us, clicked or reloaded, and no page text was read.
- **Every listing route the site links goes through the WAF** (the root links
  `jobs.` and `m.` → `msearch.`; `we.` is a shell). No host is composed.
- **Not established**: how many vacancies 51job holds; no count is stated on
  the root.
- **What would reopen it**: a listing route served without the challenge — a
  later measurement, never a solver. Nothing is declared closed (the owner's
  call).

