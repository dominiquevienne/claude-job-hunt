# Board measurement — Läkarkarriär (`lakarkarriar.se`, Sweden): the doctors' vacancies of Läkartidningen — **37 notices in its sitemap, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: lakarkarriar.se -->
<!-- script: none -->
<!-- countries: SE -->
<!-- terms-read: none-found · https://lakarkarriar.se/ · 2026-12-10 -->
<!-- content: measured · **the declared sitemap of notices (200, 08:41:02 UTC) holds 37 addresses; the home page (200, 08:38:09 UTC) counts them by specialty and shows only a few** · 2026-12-10 -->
<!-- witness: none: no total is stated, and the 37 of the sitemap were not opened one by one · 2026-12-10 -->

**What it is:** The job pages of the Swedish Medical Association's journal, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Not only jobs**: grants, practices for sale and premises to let are in the same list. Keep the job specialties, count the rest apart.
- **The advert prints a name, a telephone and an e-mail: never emitted.**
- No `JobPosting`: the closing date is in the text («Sista ansökningsdag»).
- The home page also links adverts on other sites: they are not its own.
- **Terms:** no page of terms was found; the footer reserves the reprinting of articles and pictures (2026-12-10).

**Ticket:** #2278 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
