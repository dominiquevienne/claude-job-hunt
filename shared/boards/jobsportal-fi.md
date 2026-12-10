# Board adapter — Jobs Portal (`www.jobsportal.fi`, Finland): jobs in Finland for English speakers, many of them remote, shipped as `jobsportal_fi.py` — **957 adverts in the declared sitemap, 896 of them posted within 60 days; the 60 newest opened, 60 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.jobsportal.fi -->
<!-- script: jobsportal_fi.py -->
<!-- countries: FI -->
<!-- terms-read: none-found · https://www.jobsportal.fi/about/ · 2026-12-10 -->
<!-- content: measured · **`jobsportal_fi.py list`, 2026-12-10 20:34:58–20:36:59Z, exit 0: 957 adverts listed, 61 older than 60 days not opened, the 60 newest opened, 60 emitted, 836 not opened and said so** · 2026-12-10 -->
<!-- witness: none — the site states no total; 957 is the sitemap's own count · 2026-12-10 -->

**What it is:** a Finnish board for English speakers, «curated» since 2018, with many adverts taken
from remote-job boards.

**The terms:** the site links none. «About» was read on 2026-12-10 at 20:33Z.

**The rules:** the pager and every filter are refused (`/*?page=`, `/*?q=`, `/*?location=`…); the
adverts and the declared sitemap are not. **The sitemap lists every advert, so no refused address is
needed.** *Corrected the same day: this card first said that only the 10 adverts of the home page could
be reached.* 2 s between requests is ours.

**The route:** `/sitemap.xml`, then the adverts one by one, newest first, each with a `JobPosting`. An
address carries the title: give `--query` with the user's words. By default 60 adverts are opened, about
two minutes; `--full` opens them all, about half an hour.

**Traps:**

- **The closing date is computed, not written by the employer**: the posting date plus 45 days, or the
  day of the visit plus 30, even on an advert of September. 12 of 12 compared on 2026-12-10. The script
  never emits such a date; it sets aside an advert of more than 60 days, whatever its closing date says.
- **«FI» is stated on every advert**, «Remote (Europe)» included. A remote advert leaves with
  `kind: "Remote"` and no country: 37 of the 60. The site itself warns that some have location limits.
- The salary is rarely given: 6 of the 60.
- The advert's page can name a contact or an outside form: never emitted, never opened.

**Ticket:** #2132 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
