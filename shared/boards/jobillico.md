# Board measurement — Jobillico (`www.jobillico.com`, Canada): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobillico.com -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://www.jobillico.com/termes-conditions · 2026-12-10 -->
<!-- content: indeterminate · **one tab `navigate` to `/en` on 2026-12-10 at 08:28:45 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 18:29Z: «Il est strictement interdit pour les utilisateurs d'avoir recours à un logiciel (robot crawler) permettant de parcourir les pages du site web de Jobillico à la recherche de contenus […] et de les télécharger.». No script is shipped, and no request goes to this host (#2273).

**What it is:** A Canadian private board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2225 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
