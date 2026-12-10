# Board measurement — Agrarjobbörse (`www.agrarjobboerse.de`, Germany): the farming job exchange — **15 adverts on the list page in a real tab, while plain HTTP says «Keine Ergebnisse»**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.agrarjobboerse.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- terms-read: no-clause · https://www.agrarjobboerse.de/de-de/ueber-uns/nutzungsbedingungen/nutzungsbedingungen-agrarjobboerse · 2026-12-10 -->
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

## Why no script reads the list

Read on 2026-12-10 at 20:33 and 20:40Z, with plain GETs only.

- **The terms** are one page below the address this card gave first. They name no robot; they protect the site's own texts and
  pictures, which are never copied.
- **The list is filled by a script under `/assets/`.** The `robots.txt` writes `Disallow` for `/assets/`, `/data/`, `/jobs/` and
  `/services/` below the group of one other robot, with a blank line and a comment in between. Read to the letter it binds that
  robot only; the publisher most likely meant everyone. The intention is honoured: that script was not read, and no address it
  may call is asked by a client.
- The tab stays the route.

**Ticket:** #2147 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
