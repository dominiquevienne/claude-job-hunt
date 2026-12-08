# Board measurement — InfoJobs Brasil (`www.infojobs.com.br`): 403 to our client on the rules file and on the root; the rules are unread, so nothing further is probed

<!-- verified: 2026-12-08 -->

<!-- hosts: www.infojobs.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- content: indeterminate · `/robots.txt` 403, 9 361 B (21:08:20Z), md5 `b4d430eef0870e6caaef966170b33157`; `/` 403, 9 324 B (21:15:50Z), md5 `e7ef43fee9c1b2d28f0e524aefe83161` — two refusal bodies of nearly the same size and different prints, a page that varies (not kept: the tool keeps no refusal body). No vendor header · 2026-12-08 -->
<!-- witness: none read · 2026-12-08 -->
<!-- route: none · not feasible, bound 2 (an antirobot is never got past): the browser tab on `/` (21:19–21:21Z) shows an interstitial titled «Azure WAF», checking the browser; our client gets 403 on the rules file and the root · 2026-12-08 -->

A missed read of `robots.txt` means no rules, `certain: False` (#283). The root refused too.
**Browser route, 2026-12-08 21:19–21:21Z** (pilot's order: a `robots.txt` unreadable in 403 means no
rules, #283, so the tab is permitted; stop at any interstitial): `/` in the tab shows a page titled
**«Azure WAF»**, «checking your browser». **That's an antirobot interstitial: stopped there**,
nothing clicked. The varying refusal body was that challenge. Antirobots are never got past, so
this host stays closed to every route as long as it shows one.
