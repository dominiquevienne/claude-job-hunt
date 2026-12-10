# Board measurement — Agrarjobbörse (`www.agrarjobboerse.de`, Germany): the farming job exchange — **15 adverts on the list page in a real tab, while plain HTTP says «Keine Ergebnisse»**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.agrarjobboerse.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- terms-read: no-clause · https://www.agrarjobboerse.de/de-de/ueber-uns/nutzungsbedingungen/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:37:01 UTC: `/de-de/jobboerse/stellenangebote` displays 15 adverts, each with its place, trade and starting date; scrolling adds none and no pager was found. No total is stated** · 2026-12-10 -->
<!-- content: indeterminate · **`/de-de/jobboerse/stellenangebote` (200, 07:23:41 UTC) and the home page's own filter (07:26:03 UTC) both say «Keine Ergebnisse gefunden», while `/` links 3 live adverts. The cause is not known** · 2026-12-10 -->
<!-- witness: none — no total and no list were read · 2026-12-10 -->
<!-- route: browser · 15 · 2026-12-10 -->

**What it is:** The farming job exchange run by the Chamber of Agriculture of Lower Saxony.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **Plain HTTP says «Keine Ergebnisse» while the page holds adverts**: that zero is never a measure.
- The advert read was in Switzerland, with a `JobPosting`.
- People looking for work have their own section: never read.

## The tab of 2026-12-10

**The recipe.** Open the list, set a trade, a word or a place in the page's own filter, click «Filtern», read the cards.

- **15 is what the page shows, not the exchange's size**: narrow by trade to see more.
- The posting date is in the advert's address («vom-05-12-2026»).
- **Corrected the same day**: a first tab at 08:12 had counted 0, because it looked for the wrong form of link.
- Some posts are in Switzerland: read the place.

**Ticket:** #2147 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
