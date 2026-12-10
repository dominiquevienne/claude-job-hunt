# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/sn/emploi`, Senegal): the directory's jobs section — «4 478 résultats» of every date, 2 open on 2026-12-10; adapter `goafrica.py --country sn` (#2051)

<!-- verified: 2026-12-10 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: SN -->
<!-- content: measured · **`goafrica.py jobs --country sn`, 2026-12-10 07:19:11–07:21:32Z, exit 0: 2 open adverts emitted, 1 by its deadline and 1 without a deadline but posted at most 60 days ago. The list states 4478 résultats (every date); 3 list pages, 68 advert pages read: 12 expired, 54 without a deadline and posted more than 60 days ago, 0 unreadable; stopped at the first card posted before 2026-06-13 (job-6819, 2026-06-11), a window of 180 days.** · 2026-12-10 -->
<!-- witness: «4 478 résultats» on `/sn/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-10 -->

**The same adapter as the eleven other sections.** The address `/sn/emploi` was measured by ab with
`fetch-body.py` before it was declared; the guard is `*`, token `claude-user` (ClaudeBot is refused by
its own group, which does not bind Claude-User).

**Two limits, two roles.** The list is newest first. **180 days bound the walk**: it stops at the first
card posted earlier (`--days N` widens it). **60 days bound what is emitted without a deadline**
(`--max-age N`): most Senegalese adverts write none, 55 of the 68 read. An advert with a deadline is
emitted while that day has not passed, whatever its age.

**Why 2 of 4 478:** the count is of every advert ever posted. What the 4 410 not read would give is not
established; an advert older than 180 days with a deadline still ahead would be missed (Benin has some).

The second rule is new on 2026-12-10 and applies to the twelve sections. The other cards' counts, dated
before it, never included an advert without a deadline.
