# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/cm/emploi`, Cameroon): the directory's jobs section — «83 résultats» on 2026-12-09, 2 open; adapter `goafrica.py --country cm` (#1968)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: CM -->
<!-- content: measured · **`goafrica.py jobs --country cm`, 2026-12-09 17:05:47–17:06:10Z, exit 0: 2 open advert(s) emitted; the first advert of the list (newest first), job-23676, posted 2026-12-09, closing 2027-01-02. The list states 83 résultats (every date); 1 list page(s), 11 advert page(s) read: 8 expired, 1 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-20369, 2026-06-10), a window of 180 days.** · 2026-12-09 -->
<!-- witness: «83 résultats» on `/cm/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-09 -->

**The same adapter as Niger, Gabon, Congo, Djibouti and Mali** (#1968). The address
`/cm/emploi` was measured by ab with `fetch-body.py` before it was declared; the guard is `*`,
token `claude-user` (ClaudeBot is refused by its own group, which does not bind Claude-User).

**The walk (since 2026-12-09):** the list's cards newest first, each advert's own page read for
its `validThrough`, **stopping at the first card whose «Posté le» is more than 180 days old**
(`--days N` widens it). Only open adverts are emitted; an advert without a deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. «83 résultats» counts every advert ever posted, so it is not a count of open ones.
