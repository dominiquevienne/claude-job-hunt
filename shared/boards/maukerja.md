# Board measurement — Maukerja (`www.maukerja.my`, Malaysia): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.maukerja.my -->
<!-- script: none -->
<!-- countries: MY -->
<!-- terms-read: forbids-automation · https://www.maukerja.my/terms-condition · 2026-12-11 -->
<!-- content: indeterminate · **one tab `navigate` to `/jobsearch/all-jobs` on 2026-12-10 at 08:25:23 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** A Malaysian board of the AJobThing group, in no card and no issue before. Its sister Ricebowl (`ricebowl`) answers over plain HTTP and shares adverts with it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2229 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the paragraphs that forbid or limit something, not every line.

The user must not engage in:

> «Mengikis, merangkak, atau mengekstrak data secara sistematik daripada Platform tanpa kebenaran bertulis kami terlebih dahulu»

In English: scraping, crawling or systematically extracting data from the platform without our prior written permission.
The text of 14 April 2026 says that its English version governs; the Malay one, which the home page links, was read.
An adapter for this board would ship off by default, like
every board refused in writing (`shared/setup.md` 5j; #2229).
