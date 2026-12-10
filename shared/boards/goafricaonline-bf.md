# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/bf/emploi`, Burkina Faso): the directory's jobs section — «419 résultats» on 2026-12-09, 3 open; adapter `goafrica.py --country bf` (#1987)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: BF -->
<!-- content: measured · **`goafrica.py jobs --country bf`, 2026-12-09 17:06:10–17:06:50Z, exit 0: 3 open advert(s) emitted; the first advert of the list (newest first), job-21191, posted 2026-10-22, closing 2026-10-29. The list states 419 résultats (every date); 1 list page(s), 19 advert page(s) read: 7 expired, 9 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-20023, 2026-05-12), a window of 180 days.** · 2026-12-09 -->
<!-- witness: «419 résultats» on `/bf/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-09 -->

**The same adapter as Niger, Gabon, Congo, Djibouti and Mali** (#1987). The address
`/bf/emploi` was measured by ab with `fetch-body.py` before it was declared; the guard is `*`,
token `claude-user` (ClaudeBot is refused by its own group, which does not bind Claude-User).

**The walk (since 2026-12-09):** the list's cards newest first, each advert's own page read for
its `validThrough`, **stopping at the first card whose «Posté le» is more than 180 days old**
(`--days N` widens it). Only open adverts are emitted; an advert without a deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. «419 résultats» counts every advert ever posted, so it is not a count of open ones.
