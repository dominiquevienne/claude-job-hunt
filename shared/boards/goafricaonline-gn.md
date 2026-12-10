# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/gn/emploi`, Guinea): the directory's jobs section — «586 résultats» on 2026-12-09, 76 open; adapter `goafrica.py --country gn` (#1968)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: GN -->
<!-- content: measured · **`goafrica.py jobs --country gn`, 2026-12-09 16:43:50–16:51:53Z, exit 0: 76 open advert(s) emitted; the first advert of the list (newest first), job-23345, posted 2026-11-10, closing 2030-07-11. The list states 586 résultats (every date); 8 list page(s), 232 advert page(s) read: 144 expired, 12 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-19942, 2026-05-12), a window of 180 days.** · 2026-12-09 -->
<!-- witness: «586 résultats» on `/gn/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-09 -->

**The same adapter as Niger, Gabon, Congo, Djibouti and Mali** (#1968). The address
`/gn/emploi` was measured by ab with `fetch-body.py` before it was declared; the guard is `*`,
token `claude-user` (ClaudeBot is refused by its own group, which does not bind Claude-User).

**The walk (since 2026-12-09):** the list's cards newest first, each advert's own page read for
its `validThrough`, **stopping at the first card whose «Posté le» is more than 180 days old**
(`--days N` widens it). Only open adverts are emitted; an advert without a deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. «586 résultats» counts every advert ever posted, so it is not a count of open ones.

**The full walk, and why the window replaced the old bound.** With no bound at all (15:32:46–15:53:59Z),
the walk read 585 advert pages and found **76 open**, where the old rule (stop after 10 expired in
a row) had stopped at 14. All 76 were posted within 168 days, and close in 2030–2031. The 180-day
window keeps all 76, reading 232 advert pages instead of 585.
