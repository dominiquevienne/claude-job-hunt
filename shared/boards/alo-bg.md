# Board measurement — ALO.BG (`www.alo.bg`, Bulgaria): «3397 обяви» announced for jobs in Bulgaria; the bare category page serves no advert, and sorting, ajax and search paging are refused IN WRITING by `robots.txt`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.alo.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- content: measured · **the bare category `/obiavi/rabota/rabota-v-stranata-predlaga/` (200, 133 023 B, 18:35:47 UTC) carries the filters, the per-region counts and «Покажи обяви 3397», and 0 advert links; its script `/load.js?nc=…&from=listing` (the page's `<base href>` is the root; 200, 206 300 B, 18:37:03 UTC, read in read-only mode) is jQuery + Bootstrap + the site's code, with no list call; the only list addresses the page writes are its sort links `?order_by=…`, refused by `Disallow: /*?order_by=*`** · 2026-12-09 -->
<!-- witness: the board's own «3397 обяви» on the bare category page; nothing emitted · 2026-12-09 -->

**What it is:** a general classifieds site. Its «Работа» section states «3 780 обяви в 4 подкатегории»:
«Работа в България» 3397, «Работа в чужбина» 34, «Търсят работа» 347, and «работа без шеф и работно
време». Only the first is job offers in Bulgaria. **«Търсят работа» is people looking for work, so
it is personal data and is never read.**

**Rules (2026-12-09, `bin/fetch-body.py`, Claude-User):** `robots.txt` returned 200, 1 496 B, md5
692d379abb57. Under `*` it lists, among others, `Disallow: /*?order_by=*`, `/*&order_by=*`,
`/*?ajax=*`, `/*&ajax=*`, `/*?map=1*`, `/searchq/*page=` and `/*action=*`, then `Allow: /`. Named
crawlers (MJ12bot, SemrushBot, Baiduspider…) are refused entirely. Neither Claude token is named.

**Why there is no route.** The bare page is allowed and serves no advert. Everything that would fill
it (sort, ajax, search paging) is under a written `Disallow`, which binds every route, a tab included.
`?order_by=time-desc`, a URL written by the page's own script, was refused by the guard and **never
read**.

**Never:** `?order_by=`, `?ajax=`, `/searchq/…page=`, «Търсят работа», sign-in, an advert page.

## `route: none` withdrawn, the same day

A `route: none` line was written here on 2026-12-09 on the pilot's decision. **Taking a host out of
the feasible belongs to the owner, per object**, as for `editus-lu.md`, so the line is withdrawn, at the
pilot's own request. Every measure above stands, and so do the written `Disallow` lines: only an
`override_robots` set by the user would reopen the list. The host stays in the feasible denominator,
without an adapter, until the owner decides.
