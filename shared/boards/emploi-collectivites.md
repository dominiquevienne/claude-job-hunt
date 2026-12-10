# Board measurement — Emploi-collectivités (`www.emploi-collectivites.fr`, France): local-government jobs — **our client is refused (403), and the tab shows a page with no advert read: 0 so far**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.emploi-collectivites.fr -->
<!-- script: none -->
<!-- countries: FR -->
<!-- content: indeterminate · **a real tab, 08:29:08 then 08:29:56 UTC: the page's title displays («Offres d’emploi Fonction Publique») without a challenge, and 0 advert links were found in it; our client gets 403 (456 bytes, «Access Denied»)** · 2026-12-10 -->
<!-- witness: none — no advert was read · 2026-12-10 -->

**What it is:** A French board for local-government posts, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

One tab was opened; nothing was clicked.

**Traps:**
- The refusal to our client is a plain «Access Denied», not a challenge; the rules file answers 403 as well, an absence of rules, not certain.
- The next measure is one real tab with a look at the page itself: whether the body was empty or built otherwise is not established.

**Ticket:** #2232 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
