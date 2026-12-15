# Board adapter — 中国公共招聘网 China Public Recruitment Network (`job.mohrss.gov.cn`, China): the Ministry of Human Resources and Social Security's public employment board — `mohrss_cn.py list`, **the newest ads page by page through the page's own form, a declared sample against «共 122990条»; the rows carry the contact's name, mobile and address, and none of them leaves**

<!-- verified: 2026-12-09 -->

<!-- hosts: job.mohrss.gov.cn -->
<!-- script: mohrss_cn.py -->
<!-- countries: CN -->
<!-- terms-read: personal-use · http://job.mohrss.gov.cn/cjobs/jobfairinfo/wzsyzn · 2026-12-15 -->
<!-- content: measured · **`mohrss_cn.py list` (default `--pages 5`) on 2026-12-09 06:02:19–06:03:23 UTC: 5 pages, 100 distinct ads, newest first (posted 2026-12-07 → 12-08, closing up to 2027-03-07), against «当前第 1 页 /共 122990条» (6,150 pages of 20)** — title, occupation, employer, district, city, monthly pay, openings, posted, closes, relaying office and source page on 100 of 100; relayed by 4 local offices (Suizhou 51, Huanggang 39, Xiantao 8, Changchun 1); contacts withheld on 0 · 2026-12-09 -->
<!-- witness: «共 N条» printed beside the pages read — a declared sample, never its denominator · 2026-12-09 -->

**China's first public-service adapter, the seventh Chinese card after 51job, 58.com, Lagou,
Liepin, Zhaopin and BOSS Zhipin. Measured 2026-12-09 05:55–06:03 UTC; issue #1871.** The host is
a subdomain of the ministry's domain `mohrss.gov.cn`, and its pages title themselves
«中国公共招聘网 - 人力资源和社会保障部». The address comes from search results on `gov.cn`; nothing
was composed. #1368 had left the public service «without a host attested by a source».

```
rules        http://…/robots.txt   HTTP 200, 0 bytes, after ~48 s — `unreadable`: allowed, never
                                   certain (#283); https:// refused the connection (05:55:03Z)
the list     /cjobs/jobinfolist/listJobinfolist   server-rendered, 20 rows per page as JSON in the
                                   hidden field #findjoblist, newest first
page N       the same address through the page's own GET form #jobinfolistForm, its 29 fields as
                                   the page renders them, pageNo = N — the pilot's decision (a)
the ad page  /cjobs/jobinfolist/cb21/showgw?id=<acb200>   the link the list's own script writes;
                                   not opened
```

**What the rows hold, and what leaves.** Each row has about 90 fields, **among them the contact's
name (`aae004`), mobile number (`aae005`) and street address (`aae006`), and the work address
(`acb202`)**. The record is an allow-list, and a test asserts that none of them is emitted. Title
and employer also pass through the telephone and e-mail scrub, since a Chinese title often
carries an 11-digit mobile.

**Fields.** `id` (`acb200`), `ledger_id` (`mohrss_cn:<id>`), `url`, `title` (`aca112`),
`occupation` (`aca111_`), `employer` (`aab004`), `district` (`aab302`), `city` (`area_`),
`pay_min`/`pay_max` (`acb241`/`acb242`, `pay_unit` CNY/month), `openings` (`acb240`), `posted`
(`s_aae397`), `closes` (`s_aae398`), `office` (the local employment office that relayed it,
`org_`), `source_page` (`ace760`, that office's own page for the ad).

**What the run is.** 6,150 pages at 2 s apart is more than three hours, so `--pages` is a
declared sample of the newest ads. The run prints «共 N条» next to what it read and never uses it
as a denominator. The same job is sometimes posted twice with two closing dates; each keeps its
own id.

**Exit codes.** 2: the first page in error or without its JSON (read twice, ten seconds apart).
6: a later page failed, brought nothing new, or had no form to the next one; or a row could not be
read. The rows read are printed. 7/8: the rules refuse or cannot be read.

## What the terms of use say

Read on 2026-12-15 by `bin/fetch-body.py` as Claude-User, at the address in this card's header: the page «网站声明»
that the home page links, on the board's own host. The earlier attempt (2026-12-11) had followed a link to
`www.cjob.gov.cn`, a name that did not resolve. No sentence names robots, crawlers or automated access.

> «任何媒体或互联网站不得擅自转载本网站由其他单位提供的招聘信息和服务内容，如需转载，必须与相应提供单位或招聘单位直接联系获得合法授权。»

In English: no media outlet or website may reprint, without permission, the recruitment information supplied to
this site by other bodies. Reprinting needs the supplying body's authorisation. The disclaimer that follows
forbids reprinting or republishing the site's own material without written authorisation. **The reading
applied:** these clauses limit republication, not reading; a person reads the list for their own search and
the plugin republishes nothing.
