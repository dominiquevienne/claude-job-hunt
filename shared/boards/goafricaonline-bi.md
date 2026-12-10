# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/bi/emploi`, Burundi): the directory's jobs section — «2 résultats» on 2026-12-09, 0 open; adapter `goafrica.py --country bi` (#1957)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: BI -->
<!-- content: measured · **`goafrica.py jobs --country bi`, 2026-12-09 17:01:14–17:01:17Z, exit 0: 0 open today — the first advert of the list (newest first), job-21812, posted 2026-08-20, closing 2026-09-18. A zero is the section's state, not a failure. The list states 2 résultats (every date); 1 list page(s), 1 advert page(s) read: 1 expired, 0 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-17922, 2026-03-20), a window of 180 days.** · 2026-12-09 -->
<!-- witness: «2 résultats» on `/bi/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-09 -->

**The same adapter as Niger, Gabon, Congo, Djibouti and Mali** (#1957). The address
`/bi/emploi` was measured by ab with `fetch-body.py` before it was declared; the guard is `*`,
token `claude-user` (ClaudeBot is refused by its own group, which does not bind Claude-User).

**The walk (since 2026-12-09):** the list's cards newest first, each advert's own page read for
its `validThrough`, **stopping at the first card whose «Posté le» is more than 180 days old**
(`--days N` widens it). Only open adverts are emitted; an advert without a deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. «2 résultats» counts every advert ever posted, so it is not a count of open ones.

Burundi's section is nearly empty: «2 résultats», the newest posted 2026-08-20 and expired.
