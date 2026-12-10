# Board measurement — Gröna jobb (`www.gronajobb.se`, Sweden): jobs in gardening, farming and forestry — **166 adverts stated, 10 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.gronajobb.se -->
<!-- script: none -->
<!-- countries: SE -->
<!-- terms-read: none-found · https://www.gronajobb.se/ · 2026-12-10 -->
<!-- content: measured · **`/jobb/` (200, 08:40:15 UTC) states «Din sökning gav 166 annonser» and gives 10 adverts; its own «more» link, `?…&take=20`, gives 20 (08:41:36 UTC), the first 10 included** · 2026-12-10 -->
<!-- witness: the site's own 166 adverts, the same on three pages read · 2026-12-10 -->

**What it is:** A Swedish board for the green trades, named by an article of Arbetsförmedlingen, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **`take` grows the page, it does not turn it**: read once with the largest `take` the site writes, never sum the pages.
- No `JobPosting`; the advert carries a publication date («Publicerad: 2026-12-10»). No closing date was seen on the one read.
- **A contact can stand in the text: never emitted.**
- **Terms:** no page of terms was found in the pages read (2026-12-10).

**Ticket:** #2277 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
