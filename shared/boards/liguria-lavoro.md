# Board measurement — Regione Liguria, annunci di lavoro (`flguest.regione.liguria.it`, Italy): Liguria's public employment service — **352 adverts stated in a real tab, 15 a page, with opening and closing dates**

<!-- verified: 2026-12-10 -->

<!-- hosts: flguest.regione.liguria.it, formazionelavoro.regione.liguria.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://flguest.regione.liguria.it/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 08:26:23 UTC: the list states «1 - 15 di 352»; its «Next» button leads to «16 - 30 di 352»; each card carries two dates, the place, the number of posts and the schooling** · 2026-12-10 -->
<!-- witness: the site's own 352 · 2026-12-10 -->
<!-- route: browser · 352 · 2026-12-10 -->

**The terms were not read**, 2026-12-10: The host that holds the terms closes its robots.txt to everyone; it was not read. Read them before any script.

**What it is:** The regional employment service of Liguria, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/public/indexannunci`, read the cards, click «Next». «Ricerca Avanzata» narrows the list.

**Traps:**
- **Over plain HTTP the page is an empty shell.**
- The two dates on the card are the opening and the closing: judge by the second.
- A card has no address of its own in the list read: an advert is cited by its title, place and dates.
- Traineeships («tirocinante») are mixed in: count them apart.
- Cards look alike (same title, same place): do not de-duplicate on the text alone.

**Ticket:** #2208 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
